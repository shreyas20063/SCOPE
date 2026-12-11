/**
 * useSimulation Hook
 *
 * Custom React hook for managing simulation state and API communication.
 * Provides:
 * - Simulation definition loading
 * - Parameter state management
 * - Debounced parameter updates
 * - Plot data management
 * - Loading and error states
 * - Animation support (Play/Pause/Reset)
 *
 * Fixed: Race conditions, overlapping requests, animation state sync
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import api from '../services/api';

const ANIMATION_BASE_INTERVAL = 50; // Base 50ms between frames (like PyQt5)
const DEBOUNCE_WAIT = 150; // Reduced from 500ms for more responsive feel
const DEBOUNCE_MAX_WAIT = 300; // Flush at least this often during a continuous drag

/**
 * Debounce utility function with cancel support
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in ms
 * @param {number} [maxWait] - Longest a call may be deferred while calls keep coming
 * @returns {Function} Debounced function with cancel method
 */
function debounce(func, wait, maxWait) {
  let timeout;
  let firstCallTime = null;
  const debouncedFn = function executedFunction(...args) {
    const now = Date.now();
    if (firstCallTime === null) firstCallTime = now;
    const later = () => {
      clearTimeout(timeout);
      firstCallTime = null;
      func(...args);
    };
    const delay = maxWait === undefined
      ? wait
      : Math.min(wait, Math.max(0, maxWait - (now - firstCallTime)));
    clearTimeout(timeout);
    timeout = setTimeout(later, delay);
  };
  debouncedFn.cancel = () => {
    clearTimeout(timeout);
    firstCallTime = null;
  };
  return debouncedFn;
}

/**
 * Custom hook for managing simulation state
 * @param {string} simId - Simulation ID
 * @returns {Object} Simulation state and methods
 */
export function useSimulation(simId) {
  // State
  const [simulation, setSimulation] = useState(null);
  const [currentParams, setCurrentParams] = useState({});
  const [plots, setPlots] = useState([]);
  const [metadata, setMetadata] = useState(null); // For formula, presets, errors
  const [isLoading, setIsLoading] = useState(true);
  const [isUpdating, setIsUpdating] = useState(false);
  const [error, setError] = useState(null);
  const [isRunning, setIsRunning] = useState(false);  // Animation state
  const [hubMismatch, setHubMismatch] = useState(null); // Hub incompatibility message

  // Refs for debouncing, animation, and request locking
  const pendingUpdates = useRef({});
  const debouncedUpdateRef = useRef(null);
  const animationIntervalRef = useRef(null);
  const isAnimatingRef = useRef(false); // Prevent overlapping animation frames
  const isFlushingRef = useRef(false); // Prevent overlapping parameter updates
  const mountedRef = useRef(true); // Track if component is mounted
  const inFlightRef = useRef(0); // Requests in flight; isUpdating is true while > 0
  const resetEpochRef = useRef(0); // Bumped by reset so older flush responses are dropped

  /**
   * Track a backend request for the isUpdating flag. Controls stay enabled
   * during updates, so requests can overlap (e.g. Reset during a flush);
   * isUpdating must stay true until the last one finishes.
   */
  const beginRequest = useCallback(() => {
    inFlightRef.current += 1;
    setIsUpdating(true);
  }, []);

  const endRequest = useCallback(() => {
    inFlightRef.current = Math.max(0, inFlightRef.current - 1);
    if (mountedRef.current && inFlightRef.current === 0) {
      setIsUpdating(false);
    }
  }, []);

  /**
   * Validate a parameter value against its definition
   */
  const validateParam = useCallback((paramDef, value) => {
    if (!paramDef) return { valid: true, value };

    let validatedValue = value;

    // Type-specific validation
    switch (paramDef.type) {
      case 'slider':
      case 'number_input':
        validatedValue = Number(value);
        if (isNaN(validatedValue)) {
          return { valid: false, error: 'Must be a number' };
        }
        if (paramDef.min !== undefined && validatedValue < paramDef.min) {
          validatedValue = paramDef.min;
        }
        if (paramDef.max !== undefined && validatedValue > paramDef.max) {
          validatedValue = paramDef.max;
        }
        break;

      case 'checkbox':
        validatedValue = Boolean(value);
        break;

      case 'select':
        const validOptions = paramDef.options?.map(opt =>
          typeof opt === 'object' ? opt.value : opt
        ) || [];
        if (validOptions.length > 0 && !validOptions.includes(value)) {
          return { valid: false, error: 'Invalid option' };
        }
        break;

      default:
        break;
    }

    return { valid: true, value: validatedValue };
  }, []);

  /**
   * Get parameter definition by name
   */
  const getParamDef = useCallback((paramName) => {
    if (!simulation?.controls) return null;
    return simulation.controls.find(p => p.name === paramName);
  }, [simulation]);

  /**
   * Send pending updates to backend
   * Protected against overlapping calls
   */
  const flushUpdates = useCallback(async () => {
    // Skip if already flushing or animation is running (animation handles updates)
    if (isFlushingRef.current) return;

    const updates = { ...pendingUpdates.current };
    pendingUpdates.current = {};

    if (Object.keys(updates).length === 0) return;

    isFlushingRef.current = true;
    beginRequest();
    const epoch = resetEpochRef.current;

    try {
      const result = await api.updateParameters(simId, updates);

      if (!mountedRef.current) return;
      // A reset started while this request was in flight; its response is
      // the newer state, so don't let this one overwrite it.
      if (epoch !== resetEpochRef.current) return;

      if (result.success) {
        setPlots(result.plots || []);
        // Update metadata if present
        if (result.metadata) {
          setMetadata(result.metadata);
        }
        // Sync animation-related params (like time_shift) from backend
        // but preserve user-controlled params to avoid slider jumping
        if (result.parameters) {
          setCurrentParams(prev => {
            const updated = { ...prev };
            // Only sync params that user isn't actively controlling
            const activeParams = Object.keys(pendingUpdates.current);
            Object.entries(result.parameters).forEach(([key, value]) => {
              if (!activeParams.includes(key)) {
                updated[key] = value;
              }
            });
            return updated;
          });
        }
        setError(null);
      } else {
        setError(result.error || 'Failed to update parameters');
      }
    } catch (err) {
      if (mountedRef.current) {
        setError(err.message || 'Update failed');
      }
    } finally {
      isFlushingRef.current = false;
      endRequest();
      if (mountedRef.current) {
        // If new updates accumulated while we were flushing, trigger another flush
        if (Object.keys(pendingUpdates.current).length > 0 && debouncedUpdateRef.current) {
          debouncedUpdateRef.current();
        }
      }
    }
  }, [simId, beginRequest, endRequest]);

  // Create debounced update function
  useEffect(() => {
    debouncedUpdateRef.current = debounce(flushUpdates, DEBOUNCE_WAIT, DEBOUNCE_MAX_WAIT);
    return () => {
      if (debouncedUpdateRef.current?.cancel) {
        debouncedUpdateRef.current.cancel();
      }
    };
  }, [flushUpdates]);

  /**
   * Update a single parameter
   * Updates are batched and debounced
   */
  const updateParam = useCallback((paramName, value) => {
    // Validate the parameter
    const paramDef = getParamDef(paramName);
    const validation = validateParam(paramDef, value);

    if (!validation.valid) {
      console.warn(`Invalid value for ${paramName}: ${validation.error}`);
      return;
    }

    // Update local state immediately for responsive UI
    setCurrentParams(prev => ({
      ...prev,
      [paramName]: validation.value,
    }));

    // Queue the update. Re-insert the key so the batch keeps the order the
    // user made changes in: the backend applies keys in order, and a later
    // edit (e.g. method) must not be overridden by an earlier one (e.g. a
    // guided scenario that sets the method).
    delete pendingUpdates.current[paramName];
    pendingUpdates.current[paramName] = validation.value;

    // Trigger debounced backend update
    if (debouncedUpdateRef.current) {
      debouncedUpdateRef.current();
    }
  }, [getParamDef, validateParam]);

  /**
   * Update multiple parameters at once
   */
  const updateParams = useCallback((params) => {
    Object.entries(params).forEach(([name, value]) => {
      updateParam(name, value);
    });
  }, [updateParam]);

  /**
   * Set parameters from URL (bypasses debounce for immediate update)
   */
  const setParamsFromUrl = useCallback(async (urlParams) => {
    if (Object.keys(urlParams).length === 0) return;

    // Validate and merge with current params
    const validatedParams = {};
    Object.entries(urlParams).forEach(([name, value]) => {
      const paramDef = simulation?.controls?.find(p => p.name === name || p.id === name);
      const validation = validateParam(paramDef, value);
      if (validation.valid) {
        validatedParams[name] = validation.value;
      }
    });

    if (Object.keys(validatedParams).length === 0) return;

    // Update local state immediately
    setCurrentParams(prev => ({
      ...prev,
      ...validatedParams,
    }));

    // Send to backend immediately (no debounce for URL params)
    beginRequest();
    try {
      const result = await api.updateParameters(simId, validatedParams);
      if (result.success) {
        setPlots(result.plots || []);
        setError(null);
      }
    } catch (err) {
      console.warn('Failed to apply URL parameters:', err);
    } finally {
      endRequest();
    }
  }, [simId, simulation?.controls, validateParam, beginRequest, endRequest]);

  /**
   * Initialize simulation with parameters
   */
  const initializeSimulation = useCallback(async (initialParams = {}) => {
    setIsLoading(true);
    setError(null);

    try {
      const result = await api.initializeSimulation(simId, initialParams);

      if (result.success) {
        setPlots(result.plots || []);
        if (result.parameters) {
          setCurrentParams(result.parameters);
        }
        return { success: true };
      } else {
        setError(result.error || 'Initialization failed');
        return { success: false, error: result.error };
      }
    } catch (err) {
      const errorMsg = err.message || 'Initialization failed';
      setError(errorMsg);
      return { success: false, error: errorMsg };
    } finally {
      setIsLoading(false);
    }
  }, [simId]);

  /**
   * Reset simulation to default parameters
   */
  const resetToDefaults = useCallback(async () => {
    // Stop animation when resetting
    setIsRunning(false);
    beginRequest();
    resetEpochRef.current += 1;
    const epoch = resetEpochRef.current;
    pendingUpdates.current = {};
    // Cancel any pending debounced updates to prevent stale overwrites
    if (debouncedUpdateRef.current?.cancel) {
      debouncedUpdateRef.current.cancel();
    }

    try {
      const result = await api.resetSimulation(simId);

      // A second reset superseded this one
      if (epoch !== resetEpochRef.current) return { success: true };

      if (result.success) {
        setPlots(result.plots || []);
        if (result.parameters) {
          // Keep edits the user made after pressing Reset (still queued)
          setCurrentParams({ ...result.parameters, ...pendingUpdates.current });
        }
        if (result.metadata) {
          setMetadata(result.metadata);
        }
        setError(null);
        return { success: true };
      } else {
        setError(result.error || 'Reset failed');
        return { success: false, error: result.error };
      }
    } catch (err) {
      const errorMsg = err.message || 'Reset failed';
      setError(errorMsg);
      return { success: false, error: errorMsg };
    } finally {
      endRequest();
    }
  }, [simId, beginRequest, endRequest]);

  /**
   * Toggle animation (play/pause)
   */
  const toggleAnimation = useCallback(() => {
    setIsRunning(prev => !prev);
  }, []);

  /**
   * Step forward one frame (for manual navigation)
   */
  const stepForward = useCallback(async () => {
    if (isAnimatingRef.current || !mountedRef.current) return;

    isAnimatingRef.current = true;
    beginRequest();

    try {
      const result = await api.executeSimulation(simId, 'step_forward', {});

      if (!mountedRef.current) return;

      if (result.success) {
        setPlots(result.plots || []);
        if (result.parameters) {
          setCurrentParams(prev => ({ ...prev, ...result.parameters }));
        }
        if (result.metadata) {
          setMetadata(result.metadata);
        }
      }
    } catch (err) {
      console.error('Step forward failed:', err);
    } finally {
      isAnimatingRef.current = false;
      endRequest();
    }
  }, [simId, beginRequest, endRequest]);

  /**
   * Step backward one frame (for manual navigation)
   */
  const stepBackward = useCallback(async () => {
    if (isAnimatingRef.current || !mountedRef.current) return;

    isAnimatingRef.current = true;
    beginRequest();

    try {
      const result = await api.executeSimulation(simId, 'step_backward', {});

      if (!mountedRef.current) return;

      if (result.success) {
        setPlots(result.plots || []);
        if (result.parameters) {
          setCurrentParams(prev => ({ ...prev, ...result.parameters }));
        }
        if (result.metadata) {
          setMetadata(result.metadata);
        }
      }
    } catch (err) {
      console.error('Step backward failed:', err);
    } finally {
      isAnimatingRef.current = false;
      endRequest();
    }
  }, [simId, beginRequest, endRequest]);

  /**
   * Advance animation by one frame
   * Protected against overlapping calls - waits for previous frame to complete
   */
  const advanceFrame = useCallback(async () => {
    // Skip if previous frame is still processing
    if (isAnimatingRef.current || !mountedRef.current) return;

    isAnimatingRef.current = true;

    try {
      const result = await api.advanceFrame(simId);

      if (!mountedRef.current) return;

      if (result.success) {
        setPlots(result.plots || []);
        // Update metadata if present
        if (result.metadata) {
          setMetadata(result.metadata);
        }
        // Sync animation params (like time_shift) from backend
        if (result.parameters) {
          setCurrentParams(prev => ({
            ...prev,
            ...result.parameters,
          }));
        }
      }
    } catch (err) {
      console.error('Animation frame failed:', err);
    } finally {
      isAnimatingRef.current = false;
    }
  }, [simId]);

  /**
   * Handle button actions (play_pause, reset)
   */
  const handleButtonAction = useCallback(async (buttonName, actionParams = {}) => {
    if (buttonName === 'play_pause') {
      toggleAnimation();
    } else if (buttonName === 'reset') {
      resetToDefaults();
    } else {
      // Route custom button actions to backend handle_action
      try {
        beginRequest();
        const result = await api.executeSimulation(simId, buttonName, actionParams);
        if (!mountedRef.current) return;
        if (result.success) {
          setPlots(result.plots || []);
          if (result.parameters) {
            setCurrentParams(prev => ({ ...prev, ...result.parameters }));
          }
          if (result.metadata) {
            setMetadata(result.metadata);
          }
        }
      } catch (err) {
        console.error(`Button action '${buttonName}' failed:`, err);
      } finally {
        endRequest();
      }
    }
  }, [toggleAnimation, resetToDefaults, simId, beginRequest, endRequest]);

  // Animation loop effect - uses setTimeout chain to prevent overlapping
  // Uses animation_speed from currentParams for speed control
  useEffect(() => {
    let timeoutId = null;
    let isActive = false;

    const runAnimationLoop = async () => {
      if (!isActive || !isRunning) return;

      await advanceFrame();

      // Schedule next frame only after current one completes
      // Use animation_speed from params (default 1.0x)
      if (isActive && isRunning) {
        const speed = currentParams.animation_speed || 1.0;
        const interval = Math.max(20, Math.floor(ANIMATION_BASE_INTERVAL / speed));
        timeoutId = setTimeout(runAnimationLoop, interval);
      }
    };

    if (isRunning) {
      isActive = true;
      // Cancel any pending debounced updates when animation starts
      if (debouncedUpdateRef.current?.cancel) {
        debouncedUpdateRef.current.cancel();
      }
      // Flush any pending updates immediately before starting animation
      const pendingKeys = Object.keys(pendingUpdates.current);
      if (pendingKeys.length > 0) {
        flushUpdates();
      }
      // Start the animation loop
      runAnimationLoop();
    }

    return () => {
      isActive = false;
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
    };
  }, [isRunning, advanceFrame, flushUpdates, currentParams.animation_speed]);

  /**
   * Load simulation definition and initial state
   */
  useEffect(() => {
    mountedRef.current = true;

    async function loadSimulation() {
      if (!simId) {
        setError('No simulation ID provided');
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setError(null);

      try {
        // Fetch simulation definition
        const simResult = await api.getSimulation(simId);

        if (!mountedRef.current) return;

        if (!simResult.success) {
          setError(simResult.error || 'Failed to load simulation');
          setIsLoading(false);
          return;
        }

        setSimulation(simResult.data);

        // Set default parameters from definition
        const defaults = simResult.data.default_params || {};
        setCurrentParams(defaults);

        // Check if this simulation has an active simulator
        if (simResult.data.has_simulator) {
          // Fetch current state (initializes simulator if needed)
          let stateResult = await api.getSimulationState(simId);

          // Retry once on failure (handles intermittent backend init errors)
          if (!stateResult.success) {
            console.warn('Initial state load failed, retrying...', stateResult.error);
            await new Promise(r => setTimeout(r, 500));
            if (!mountedRef.current) return;
            stateResult = await api.getSimulationState(simId);
          }

          if (!mountedRef.current) return;

          if (stateResult.success) {
            setPlots(stateResult.plots || []);
            if (stateResult.parameters) {
              setCurrentParams(stateResult.parameters);
            }
            if (stateResult.metadata) {
              setMetadata(stateResult.metadata);
            }

            // --- Hub auto-read ---
            const hubSlots = stateResult.metadata?.hub_slots;
            const hubDomain = stateResult.metadata?.hub_domain || 'ct';
            // Domain-flexible sims (e.g. signal_flow_scope) accept payloads
            // in either CT or DT and auto-switch their runtime mode via their
            // backend from_hub_data. Skip the frontend's domain mismatch
            // banner for them — the backend will validate and either accept
            // the import or return false to surface a real error.
            const hubDomainFlexible = !!stateResult.metadata?.hub_domain_flexible;
            // Producer-only sims (hub_producer_only) export to the Hub and never
            // import from it, so there is nothing to pull and nothing to warn
            // about: the domain / MIMO banners below said "Hub data was not
            // applied" as if it could have been (BUG-197).
            const hubProducerOnly = !!stateResult.metadata?.hub_producer_only;
            if (hubSlots && hubSlots.length > 0 && !hubProducerOnly) {
              try {
                const stored = localStorage.getItem('systemHub');
                if (stored) {
                  const hubState = JSON.parse(stored);
                  for (const slot of hubSlots) {
                    const hubData = hubState[slot];
                    if (!hubData) continue;
                    // Custom-from-hub sims (Path A) delegate to the backend which
                    // handles any payload shape — tf, ss, transfer_matrix, block_diagram.
                    // Only Path B (standard frontend mapping) actually needs tf or ss.
                    // hasCustomFromHub MUST be resolved before the tf/ss guard so MIMO
                    // payloads (no tf, only transfer_matrix) and block_diagram pass-throughs
                    // (no tf, no ss) are not silently dropped for Path A sims.
                    const hasCustomFromHub = !!stateResult.metadata?.has_custom_from_hub_data;
                    if (!hasCustomFromHub && !hubData.tf && !hubData.ss) continue;
                    // Domain check (skip for domain-flexible sims)
                    if (!hubDomainFlexible && hubData.domain && hubData.domain !== hubDomain) {
                      const domainLabels = { ct: 'continuous-time', dt: 'discrete-time' };
                      setHubMismatch(
                        `Hub contains a ${domainLabels[hubData.domain] || hubData.domain} system — this simulation works in ${domainLabels[hubDomain] || hubDomain}. Hub data was not applied.`
                      );
                      continue;
                    }
                    // SISO/MIMO check (skip for sims with custom from_hub_data —
                    // their backend method does its own dimension validation, and
                    // some of them — e.g. mimo_design_studio — legitimately accept
                    // MIMO payloads).
                    const hubDims = hubData.dimensions || {};
                    const simDims = stateResult.metadata?.hub_dimensions || { m: 1, p: 1 };
                    if (!hasCustomFromHub && simDims.m === 1 && simDims.p === 1 &&
                        (hubDims.m > 1 || hubDims.p > 1)) {
                      setHubMismatch(
                        `Hub contains a ${hubDims.m}×${hubDims.p} MIMO system — this simulation supports SISO only. Hub data was not applied.`
                      );
                      continue;
                    }

                    // --- Path A: backend from_hub_data (single source of truth) ---
                    // Sims with non-standard parameter schemas (mimo_design_studio's
                    // matrix_a..d, ode_laplace_solver's input_coeffs/output_coeffs,
                    // dt_system_representations' b/a_coefficients, signal_flow_scope's
                    // block_diagram payload) and producer-only sims that should
                    // reject hub pulls (block_diagram_builder, routh_hurwitz,
                    // second_order_system, laplace_roc, z_transform_roc,
                    // nonlinear_control_lab) all override BaseSimulator.from_hub_data.
                    // The backend reports this via metadata.has_custom_from_hub_data,
                    // and we delegate the entire injection to the backend so the
                    // frontend never has to know about per-sim parameter quirks.
                    if (hasCustomFromHub) {
                      const hubResult = await api.executeSimulation(simId, 'from_hub_data', { hub_data: hubData });
                      if (hubResult.success && mountedRef.current) {
                        const data = hubResult.data || hubResult;
                        if (data.plots) setPlots(data.plots);
                        if (data.parameters) setCurrentParams(data.parameters);
                        if (data.metadata) {
                          setMetadata(prev => ({ ...prev, ...data.metadata, _hubSynced: true }));
                        }
                      } else if (!hubResult.success && mountedRef.current &&
                                 !stateResult.metadata?.hub_producer_only) {
                        // A genuine consumer rejected this payload (dimension/
                        // shape mismatch its backend couldn't absorb) — tell the
                        // user instead of failing silently. Producer-only sims
                        // (hub_producer_only) reject every pull by design and
                        // stay silent.
                        setHubMismatch(
                          hubResult.error ||
                          'Hub data is not compatible with this simulation. Hub data was not applied.'
                        );
                      }
                      break;
                    }

                    // --- Path B: standard frontend mapping (Tier 1 sims) ---
                    // Build the param patch from the hub TF/SS using hardcoded key
                    // lists. Only sims with standard schemas hit this path.
                    const hubParams = {};
                    const controls = simResult.data.controls || [];
                    // TF coefficients (numerator / denominator)
                    if (hubData.tf) {
                      const numKeys = ['numerator', 'num_coeffs', 'custom_num', 'plant_num', 'tf_numerator'];
                      const denKeys = ['denominator', 'den_coeffs', 'custom_den', 'plant_den', 'tf_denominator', 'poly_coeffs'];
                      for (const ctrl of controls) {
                        if (numKeys.includes(ctrl.name)) hubParams[ctrl.name] = hubData.tf.num.join(', ');
                        if (denKeys.includes(ctrl.name)) hubParams[ctrl.name] = hubData.tf.den.join(', ');
                      }
                    }
                    // SS matrices (matrix_a, matrix_b, matrix_c, matrix_d)
                    if (hubData.ss) {
                      const matrixKeys = { matrix_a: 'A', matrix_b: 'B', matrix_c: 'C', matrix_d: 'D' };
                      for (const ctrl of controls) {
                        const ssKey = matrixKeys[ctrl.name];
                        if (ssKey && hubData.ss[ssKey]) {
                          const mat = hubData.ss[ssKey];
                          hubParams[ctrl.name] = mat.map(row =>
                            (Array.isArray(row) ? row : [row]).join(', ')
                          ).join('; ');
                        }
                      }
                    }
                    // Auto-switch preset to 'custom' so the injected TF is used.
                    // system_preset is included for eigenfunction_tester which
                    // uses that name instead of the more common preset/plant_preset.
                    const presetKeys = ['preset', 'plant_preset', 'system_preset'];
                    for (const ctrl of controls) {
                      if (presetKeys.includes(ctrl.name) && ctrl.options) {
                        const hasCustom = ctrl.options.some(o => (o.value || o) === 'custom');
                        if (hasCustom && Object.keys(hubParams).length > 0) {
                          hubParams[ctrl.name] = 'custom';
                        }
                      }
                    }
                    if (Object.keys(hubParams).length > 0) {
                      const hubResult = await api.updateParameters(simId, hubParams);
                      if (hubResult.success && mountedRef.current) {
                        setPlots(hubResult.plots || []);
                        if (hubResult.parameters) setCurrentParams(hubResult.parameters);
                        if (hubResult.metadata) setMetadata(prev => ({ ...prev, ...hubResult.metadata, _hubSynced: true }));
                      }
                    }
                    break; // Only first matching slot
                  }
                }
              } catch (err) {
                console.warn('[useSimulation] Hub auto-read failed:', err);
              }
            }
          } else {
            // Still show the simulation, just no plots
            console.warn('Could not load simulation state:', stateResult.error);
          }
        }
      } catch (err) {
        if (mountedRef.current) {
          setError(err.message || 'Failed to load simulation');
        }
      } finally {
        if (mountedRef.current) {
          setIsLoading(false);
        }
      }
    }

    loadSimulation();

    return () => {
      mountedRef.current = false;
      // Reset animation refs on unmount
      isAnimatingRef.current = false;
      isFlushingRef.current = false;
    };
  }, [simId]);

  return {
    // State
    simulation,
    currentParams,
    plots,
    metadata,
    isLoading,
    isUpdating,
    error,
    isRunning,

    // Methods
    updateParam,
    updateParams,
    setParamsFromUrl,
    initializeSimulation,
    resetToDefaults,
    toggleAnimation,
    stepForward,
    stepBackward,
    handleButtonAction,

    // Utilities
    getParamDef,
    validateParam,
    setMetadata,

    // Hub
    hubSlots: metadata?.hub_slots || [],
    hubDomain: metadata?.hub_domain || 'ct',
    hubMismatch,
  };
}

export default useSimulation;
