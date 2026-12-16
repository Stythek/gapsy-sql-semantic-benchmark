"""Thin clients for the model providers (Anthropic, OpenAI, OpenAI-compatible such as
OpenRouter, Ollama) and an offline mock.

Every call sends one user message (the full prompt) and returns a dict with
text, model (as reported by the provider), input_tokens and output_tokens (for
reasoning models including the thinking tokens), and reasoning_tokens where the
provider reports them separately.

Provider-specific settings such as the effort level are taken unchanged from
config/experiment.yaml ("params") and sent in the request body (extra_body),
so they can be adapted to the current API documentation without changing the
code and without depending on the SDK version. For Ollama, "params" are the
model options and "request" holds top-level fields such as think; Ollama runs
also report the generation speed (tokens_per_s) and the length of the thinking
text.
"""

import json
import os
import random

import requests


def _openai_call(spec, prompt, params):
    """Call a model through the OpenAI chat completions API or a compatible service.

    Args:
        spec (dict): Model entry from the configuration. Uses "provider"
            ("openai" or "openai_compatible"), "model", "api_key_env", and for
            compatible services "base_url" or "base_url_env".
        prompt (str): The complete prompt, sent as one user message.
        params (dict): Settings sent unchanged in the request body, for example
            reasoning_effort, or reasoning and provider routing for OpenRouter.

    Returns:
        dict: "text", "model", "input_tokens", "output_tokens" (including
        reasoning tokens), "reasoning_tokens" (None if not reported), and
        "served_by" if the service names the host that answered (OpenRouter).

    Raises:
        RuntimeError: If a compatible service has no base URL.
        KeyError: If the API key variable is not set in the environment.
        openai.OpenAIError: Network, authentication, or rate-limit errors;
            run_experiment.py records them as api_error and retries them on
            the next start.
    """
    from openai import OpenAI  # imported here so that the mock runs without the package

    if spec["provider"] == "openai_compatible":
        # base URL from an environment variable (if configured) or directly from the configuration
        base_url = (
            os.environ.get(spec["base_url_env"], "") if spec.get("base_url_env") else ""
        ) or spec.get("base_url")
        if not base_url:
            raise RuntimeError(
                "no base URL: set base_url or base_url_env in config/experiment.yaml"
            )
        client = OpenAI(api_key=os.environ[spec["api_key_env"]], base_url=base_url)
    else:
        client = OpenAI(api_key=os.environ[spec.get("api_key_env", "OPENAI_API_KEY")])
    response = client.chat.completions.create(
        model=spec["model"],
        messages=[{"role": "user", "content": prompt}],
        extra_body=params or None,
    )
    usage = response.usage
    # reasoning tokens are reported separately by some providers (part of completion_tokens)
    token_details = getattr(usage, "completion_tokens_details", None)
    result = {
        "text": response.choices[0].message.content or "",
        "model": response.model,
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens,
        "reasoning_tokens": getattr(token_details, "reasoning_tokens", None)
        if token_details
        else None,
    }
    # Routing services such as OpenRouter name the host that answered in an extra
    # top-level field; keep it so that every run shows where it was served.
    served_by = (getattr(response, "model_extra", None) or {}).get("provider")
    if served_by:
        result["served_by"] = served_by
    return result


def call_model(spec, prompt, mock_answers=None, question_id=None):
    """Send one prompt to the configured model and return the answer with usage data.

    Args:
        spec (dict): Model entry from the configuration ("provider", "model",
            "params", and provider-specific fields).
        prompt (str): The complete prompt, sent as one user message (no system
            prompt, no conversation history).
        mock_answers (dict, optional): For the mock provider only: question id
            -> (gold SQL, reference request). Defaults to None.
        question_id (str, optional): Question id, needed by the mock provider.
            Defaults to None.

    Returns:
        dict: Always "text", "model", "input_tokens", "output_tokens".
        Anthropic adds "stop_reason" ("max_tokens" shows an answer cut off by
        the token limit). OpenAI-compatible providers add "reasoning_tokens"
        and possibly "served_by". Ollama adds "thinking_chars" and
        "tokens_per_s".

    Raises:
        ValueError: For an unknown provider.
        Exception: Errors of the provider SDK or HTTP request (see _openai_call).

    Note:
        No temperature is set unless params contain one. There are no retries
        here; failed calls are retried by restarting run_experiment.py.
    """
    provider = spec["provider"]
    params = dict(spec.get("params") or {})  # copy: max_tokens is removed below
    if provider == "anthropic":
        import anthropic  # imported here so that the mock runs without the package

        client = anthropic.Anthropic(
            api_key=os.environ[spec.get("api_key_env", "ANTHROPIC_API_KEY")]
        )
        # max_tokens is a required argument and covers thinking and answer together
        max_tokens = params.pop("max_tokens", 16000)
        response = client.messages.create(
            model=spec["model"],
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
            extra_body=params or None,
        )
        # only the text blocks form the answer; thinking blocks are dropped
        text = "".join(
            block.text
            for block in response.content
            if getattr(block, "type", "") == "text"
        )
        return {
            "text": text,
            "model": response.model,
            "stop_reason": response.stop_reason,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
    if provider in ("openai", "openai_compatible"):
        return _openai_call(spec, prompt, params)
    if provider == "ollama":
        url = os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/api/chat"
        # "params" become model options (num_ctx, temperature, ...); "request" holds
        # top-level fields of the Ollama chat API such as think or keep_alive.
        body = {
            "model": spec["model"],
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": params,
            **(spec.get("request") or {}),
        }
        response = requests.post(
            url, json=body, timeout=3600
        )  # local models can be slow
        response.raise_for_status()
        data = response.json()
        generation_seconds = (
            data.get("eval_duration") or 0
        ) / 1e9  # Ollama reports nanoseconds
        tokens_per_second = (
            round(data["eval_count"] / generation_seconds, 1)
            if generation_seconds and data.get("eval_count")
            else None
        )
        return {
            "text": data["message"]["content"],
            "model": data.get("model", spec["model"]),
            "input_tokens": data.get("prompt_eval_count"),
            "output_tokens": data.get("eval_count"),
            "thinking_chars": len(data["message"].get("thinking") or ""),
            "tokens_per_s": tokens_per_second,
        }
    if provider == "mock":
        return _mock(prompt, mock_answers or {}, question_id)
    raise ValueError(f"unknown provider {provider}")


def _mock(prompt, answers, question_id):
    """Offline stand-in model for smoke tests: replays the gold answers with some noise.

    Recognises the condition C prompt by the phrase "semantic layer generates
    it". Condition C: 5 % refusal (always if the question has no reference
    request), 5 % unknown metric (gives a compile error), 90 % the reference
    request. Other conditions: 5 % refusal (always without gold SQL), 7 % a
    wrong query, 3 % a query on a missing table, 85 % the gold SQL.

    Args:
        prompt (str): The prompt (only used to detect condition C).
        answers (dict): Question id -> (gold SQL, reference request or None).
        question_id (str): Id of the question being answered.

    Returns:
        dict: "text" (the simulated answer), "model" ("mock"), and token counts
        estimated as characters / 4.

    Note:
        The random generator is not seeded, so every smoke test produces
        different outcomes. That is intended: the mock tests the pipeline, not
        the results.
    """
    gold_sql, reference_request = answers[question_id]
    roll = random.random()  # one random number decides what the mock answers
    if "semantic layer generates it" in prompt:  # condition C prompt
        if reference_request is None or roll < 0.05:
            text = '```json\n{"cannot_answer": "not modelled"}\n```'
        elif roll < 0.10:
            text = '```json\n{"metrics": ["unknown_metric"]}\n```'
        else:
            text = "```json\n" + json.dumps(reference_request) + "\n```"
    elif not gold_sql or roll < 0.05:
        text = "CANNOT_ANSWER: unclear"
    elif roll < 0.12:
        text = (
            "```sql\nselect sum(ss_net_profit) from store_sales\n```"  # a wrong query
        )
    elif roll < 0.15:
        text = "```sql\nselect * from no_such_table\n```"  # a failing query
    else:
        text = f"```sql\n{gold_sql}\n```"
    return {
        "text": text,
        "model": "mock",
        "input_tokens": len(prompt) // 4,
        "output_tokens": len(text) // 4,
    }
