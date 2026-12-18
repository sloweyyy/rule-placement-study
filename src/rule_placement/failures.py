"""Tell infrastructure failures from clean trials.

A trial is clean only if the agent ended on its own and every measure is there.
"""

import re

# Nothing works until a person fixes these, so the runner stops.
STOP_KINDS = {"sign_in", "billing"}
# Failures of the setup and not of the agent. These trials do not count, and they may be repeated.
# A timeout, a spent budget or a crash of the agent is an outcome of the agent and counts.
REPEAT_KINDS = STOP_KINDS | {"rate_limit", "api_error", "setup", "verifier", "recorder", "model"}
REPEAT_KINDS |= {"no_result", "not_started"}
# The runner itself repeats these once, at the end of the run. The others would fail again.
RETRY_KINDS = REPEAT_KINDS - STOP_KINDS - {"model", "not_started"}

BY_EXCEPTION = {
    "AgentAuthenticationError": "sign_in",
    "AuthenticationError": "sign_in",
    "ApiUsageLimitError": "billing",
    "ApiRateLimitError": "rate_limit",
    "RateLimitError": "rate_limit",
    "AgentTimeoutError": "timeout",
    "AgentSetupTimeoutError": "setup",
    "EnvironmentStartTimeoutError": "setup",
    "SandboxBuildFailedError": "setup",
    "HealthcheckError": "setup",
    "VerifierTimeoutError": "verifier",
    "RewardFileNotFoundError": "verifier",
    "RewardFileEmptyError": "verifier",
    "VerifierOutputParseError": "verifier",
    "ModelNotFoundError": "model",
    "NetworkConnectionError": "api_error",
}

# What the agents print when Harbor has no class for it. The log is searched only after
# the trial failed, and only in lines that the agent program wrote itself.
SIGN_IN = re.compile(
    r"Failed to refresh token|could not be refreshed|authentication_failed|authentication_error"
    r"|401 Unauthorized|invalid x-api-key|Please log out and sign in again",
    re.IGNORECASE,
)
BILLING = re.compile(r"credit balance is too low|hit your usage limit|billing_error", re.IGNORECASE)
BUDGET = re.compile(r"error_max_budget_usd")
RATE_LIMIT = re.compile(r"unexpected status 429|rate_limit_error", re.IGNORECASE)
API_ERROR = re.compile(
    r"unexpected status \d{3}|stream disconnected|error sending request|api_error", re.IGNORECASE
)

ADVICE = {
    ("codex", "sign_in"): "Sign in to Codex on the host again (codex login), then start a new run.",
    ("codex", "billing"): "The ChatGPT plan has no usage left. Wait for the reset, then start a new run.",
    ("claude-code", "sign_in"): "Anthropic refused ANTHROPIC_API_KEY. Put a valid key in .env.",
    ("claude-code", "billing"): "The Anthropic credit balance is too low. Add credit, then start a new run.",
}


def classify(result: dict | None, agent_errors: str) -> str:
    """Return the kind of failure, or "" for a clean trial.

    `agent_errors` holds the lines in which the agent program reports its own errors.
    """
    if result is None:
        return "no_result"
    exception = result.get("exception_info")
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    if exception is None:
        if not rewards:
            return "verifier"
        return "" if rewards.get("recorder_ok") else "recorder"
    name = exception["exception_type"]
    kind = BY_EXCEPTION.get(name)
    if kind in STOP_KINDS:
        return kind
    if BUDGET.search(agent_errors):
        return "budget"
    if BILLING.search(agent_errors):
        return "billing"
    if SIGN_IN.search(agent_errors):
        return "sign_in"
    if kind:
        return kind
    if RATE_LIMIT.search(agent_errors):
        return "rate_limit"
    if name.startswith("Api") or name == "UnknownApiError" or API_ERROR.search(agent_errors):
        return "api_error"
    return "agent_error"
