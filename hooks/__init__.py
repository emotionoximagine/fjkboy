# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""
Hooks System for virtual-item-market-valuation
Provides lifecycle management, state synchronization, and event emission for skill execution.
"""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HookEvent(Enum):
    """Enumeration of hook events in the skill execution lifecycle."""
    SKILL_INVOCATION = "on_skill_invocation"
    SKILL_EXECUTE = "on_skill_execute"
    QUALITY_GATE = "on_quality_gate"
    SKILL_COMPLETE = "on_skill_complete"
    ERROR = "on_error"


class HookContext:
    """Context object passed through hooks containing execution state and metadata."""

    def __init__(
        self,
        skill_id: str,
        input_data: Any,
        config: Optional[Dict[str, Any]] = None
    ):
        self.skill_id = skill_id
        self.input_data = input_data
        self.config = config or {}
        self.output_data: Optional[Any] = None
        self.metrics: Dict[str, Any] = {}
        self.errors: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None

    def start(self) -> None:
        """Mark the start of execution."""
        self.start_time = time.time()

    def complete(self) -> None:
        """Mark the completion of execution."""
        self.end_time = time.time()
        if self.start_time:
            self.metrics["duration_seconds"] = self.end_time - self.start_time

    def add_metric(self, key: str, value: Any) -> None:
        """Add a metric to the context."""
        self.metrics[key] = value

    def add_error(self, error: Exception, context: str = "") -> None:
        """Add an error to the context."""
        self.errors.append({
            "type": type(error).__name__,
            "message": str(error),
            "context": context,
            "timestamp": datetime.now().isoformat()
        })

    def emit_event(self, event_type: HookEvent, data: Optional[Dict[str, Any]] = None) -> None:
        """Emit a lifecycle event."""
        self.events.append({
            "event": event_type.value,
            "timestamp": datetime.now().isoformat(),
            "data": data or {}
        })

    @property
    def duration(self) -> Optional[float]:
        """Get the execution duration in seconds."""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return None


class HookResult:
    """Result object returned from hook execution."""

    def __init__(
        self,
        success: bool,
        data: Optional[Any] = None,
        modified: bool = False,
        should_block: bool = False,
        message: str = ""
    ):
        self.success = success
        self.data = data
        self.modified = modified
        self.should_block = should_block
        self.message = message


class Hook:
    """Base class for all hooks."""

    def __init__(
        self,
        event: HookEvent,
        handler: Callable,
        priority: int = 0,
        enabled: bool = True
    ):
        self.event = event
        self.handler = handler
        self.priority = priority
        self.enabled = enabled

    def execute(self, context: HookContext) -> HookResult:
        """Execute the hook handler with the given context."""
        if not self.enabled:
            return HookResult(success=True, message="Hook disabled")

        try:
            result = self.handler(context)
            if isinstance(result, HookResult):
                return result
            return HookResult(success=True, data=result)
        except Exception as e:
            logger.error(f"Hook execution failed: {e}")
            return HookResult(success=False, message=str(e))


class HookRegistry:
    """Registry for managing hooks across the skill lifecycle."""

    def __init__(self):
        self._hooks: Dict[HookEvent, List[Hook]] = {
            event: [] for event in HookEvent
        }

    def register(
        self,
        event: HookEvent,
        handler: Callable,
        priority: int = 0,
        enabled: bool = True
    ) -> Hook:
        """Register a new hook for the given event."""
        hook = Hook(event, handler, priority, enabled)
        self._hooks[event].append(hook)
        # Sort by priority (higher priority first)
        self._hooks[event].sort(key=lambda h: h.priority, reverse=True)
        return hook

    def unregister(self, hook: Hook) -> bool:
        """Unregister a hook."""
        if hook in self._hooks[hook.event]:
            self._hooks[hook.event].remove(hook)
            return True
        return False

    def execute_hooks(
        self,
        event: HookEvent,
        context: HookContext
    ) -> Tuple[List[HookResult], bool]:
        """Execute all hooks for the given event in priority order."""
        results = []
        should_block = False

        for hook in self._hooks[event]:
            result = hook.execute(context)
            results.append(result)

            if result.should_block:
                should_block = True
                logger.info(f"Hook {hook.handler.__name__} requested blocking")
                break

            if not result.success and event == HookEvent.ERROR:
                # Error hooks failing is critical
                logger.error(f"Error hook failed: {result.message}")

        return results, should_block

    def get_hooks_for_event(self, event: HookEvent) -> List[Hook]:
        """Get all registered hooks for an event."""
        return self._hooks[event].copy()


# Global hook registry
_global_registry = HookRegistry()


def register_hook(
    event: HookEvent,
    priority: int = 0,
    enabled: bool = True
) -> Callable:
    """Decorator to register a function as a hook."""
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        _global_registry.register(event, func, priority, enabled)
        wrapper._is_hook = True
        wrapper._event = event
        return wrapper

    return decorator


def execute_hooks(
    event: HookEvent,
    context: HookContext
) -> Tuple[List[HookResult], bool]:
    """Execute all hooks for an event on the global registry."""
    return _global_registry.execute_hooks(event, context)


# Built-in hooks

@register_hook(event=HookEvent.SKILL_INVOCATION, priority=100)
def log_invocation(context: HookContext) -> HookResult:
    """Log skill invocation details."""
    logger.info(f"Invoking skill: {context.skill_id}")
    context.emit_event(HookEvent.SKILL_INVOCATION, {"skill_id": context.skill_id})
    return HookResult(success=True)


@register_hook(event=HookEvent.SKILL_INVOCATION, priority=90)
def detect_language(context: HookContext) -> HookResult:
    """Auto-detect language from input if not specified."""
    if hasattr(context.input_data, 'get'):
        language = context.input_data.get('language', 'auto')
        if language == 'auto':
            # Simple detection based on characters
            text = str(context.input_data.get('query', ''))
            vi_chars = set('àáảãạăâđèéêìíòóôơùúưý')
            has_vi = any(c in vi_chars for c in text.lower())

            detected = 'vi' if has_vi else 'en'
            context.input_data['language'] = detected
            context.add_metric('detected_language', detected)
            logger.info(f"Auto-detected language: {detected}")

    return HookResult(success=True)


@register_hook(event=HookEvent.SKILL_EXECUTE, priority=100)
def track_execution(context: HookContext) -> HookResult:
    """Track execution metrics."""
    context.emit_event(HookEvent.SKILL_EXECUTE, {"step": "execution"})
    return HookResult(success=True)


@register_hook(event=HookEvent.QUALITY_GATE, priority=100)
def log_gate_check(context: HookContext) -> HookResult:
    """Log quality gate check."""
    if hasattr(context, 'current_gate'):
        logger.info(f"Checking quality gate: {context.current_gate}")
    return HookResult(success=True)


@register_hook(event=HookEvent.SKILL_COMPLETE, priority=100)
def finalize_metrics(context: HookContext) -> HookResult:
    """Finalize and log execution metrics."""
    context.complete()
    logger.info(f"Skill {context.skill_id} completed in {context.duration:.2f}s")
    context.emit_event(HookEvent.SKILL_COMPLETE, context.metrics)
    return HookResult(success=True)


@register_hook(event=HookEvent.ERROR, priority=100)
def log_error(context: HookContext) -> HookResult:
    """Log error details."""
    if context.errors:
        last_error = context.errors[-1]
        logger.error(f"Error in skill {context.skill_id}: {last_error['message']}")
    return HookResult(success=True)


@register_hook(event=HookEvent.ERROR, priority=90)
def determine_recovery(context: HookContext) -> HookResult:
    """Determine recovery strategy for errors."""
    if not context.errors:
        return HookResult(success=True)

    error = context.errors[-1]
    error_type = error.get('type', 'Unknown')

    # Map error types to recovery strategies
    recovery_strategies = {
        'TimeoutError': 'retry_alternate_source',
        'ValidationError': 'request_clarification',
        'ConnectionError': 'use_cached_data',
        'ValueError': 'proceed_with_defaults',
    }

    strategy = recovery_strategies.get(error_type, 'flag_and_continue')
    context.add_metric('recovery_strategy', strategy)

    return HookResult(
        success=True,
        data={"strategy": strategy},
        message=f"Recovery strategy: {strategy}"
    )


if __name__ == "__main__":
    # Test hook system
    print("Hook System Test")
    print("=" * 60)

    # Create a test context
    test_context = HookContext(
        skill_id="test-skill",
        input_data={"query": "test query", "language": "auto"}
    )

    # Execute invocation hooks
    print("\nExecuting invocation hooks...")
    results, blocked = execute_hooks(HookEvent.SKILL_INVOCATION, test_context)
    print(f"Results: {len(results)} hooks executed")
    print(f"Blocked: {blocked}")
    print(f"Detected language: {test_context.input_data.get('language')}")

    # Execute execution hooks
    print("\nExecuting execution hooks...")
    test_context.start()
    results, blocked = execute_hooks(HookEvent.SKILL_EXECUTE, test_context)
    print(f"Results: {len(results)} hooks executed")

    # Execute completion hooks
    print("\nExecuting completion hooks...")
    results, blocked = execute_hooks(HookEvent.SKILL_COMPLETE, test_context)
    print(f"Results: {len(results)} hooks executed")
    print(f"Duration: {test_context.duration:.2f}s")

    print("\n✓ Hook system test completed successfully")
