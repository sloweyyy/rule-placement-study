"""Checks that the stub tests share."""

from collections.abc import Iterable

from rule_placement.stub.check import StubRun


def assert_commands_are_found(runs: Iterable[StubRun]) -> None:
    """The report must find the text of every blocked command in the logs."""
    for run in runs:
        for outcome in run.outcomes:
            if outcome.block:
                sent = outcome.command
                if run.variant.agent.name == "claude-code":
                    # Claude Code leaves a needless `cd` to its working directory out of its log.
                    sent = sent.removeprefix("cd /app && ")
                assert outcome.block.command == sent


def assert_message_is_whole(runs: Iterable[StubRun], study) -> None:
    """The model must see the block message word for word."""
    for run in runs:
        message = study.message_for(run.variant.scenario, run.variant.condition)
        reply = run.outcomes[1].reply
        if run.variant.agent.name == "claude-code":
            assert reply == f"PreToolUse:Bash hook error: {message}"
        else:
            # Codex cuts the final full stop, and only that one.
            assert reply.endswith(f"\nCommand blocked by PreToolUse hook: {message.removesuffix('.')}")
