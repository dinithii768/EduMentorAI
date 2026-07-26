"""
EduMentor AI - Model Router
Selects the right model for each sub-task

Pattern: Router Pattern
- Routes different tasks to different models
- Based on cost, latency, context, quality

Model Selection Strategy:
┌─────────────────┬──────────────────────┬───────────────────┐
│ Sub-task        │ Model                │ Why               │
├─────────────────┼──────────────────────┼───────────────────┤
│ Intent routing  │ Llama 3.1 8B (Groq) │ Ultra-fast, cheap │
│ RAG synthesis   │ Llama 3.1 8B (Groq) │ Fast, sufficient  │
│ Career planning │ Claude 3 Haiku (OR) │ Quality reasoning │
│ Admission guide │ Claude 3 Haiku (OR) │ Accurate output   │
│ Reflection      │ Llama 3.1 70B(Groq) │ Strong reasoning  │
│ Orchestration   │ Llama 3.1 8B (Groq) │ Lightweight coord │
└─────────────────┴──────────────────────┴───────────────────┘
"""

import os
from typing import Dict, Any, Optional
from config import MODEL_CONFIG, get_api_keys


class ModelRouter:
    """
    Routes tasks to appropriate LLM models.

    Implements Router Pattern:
    - Cheap/fast models for routing and simple tasks
    - Quality models for complex reasoning
    """

    def __init__(self):
        self.api_keys = get_api_keys()
        self._groq_client = None
        self._openrouter_client = None

    def get_groq_client(self):
        """Get or create Groq client."""
        if not self._groq_client:
            try:
                from groq import Groq
                api_key = self.api_keys.get("groq", "")
                if not api_key:
                    raise ValueError(
                        "GROQ_API_KEY not found in secrets"
                    )
                self._groq_client = Groq(api_key=api_key)
            except ImportError:
                raise ImportError(
                    "groq not installed: pip install groq"
                )
        return self._groq_client

    def get_openrouter_client(self):
        """Get or create OpenRouter client."""
        if not self._openrouter_client:
            try:
                from openai import OpenAI
                api_key = self.api_keys.get("openrouter", "")
                if not api_key:
                    # Fallback to Groq if no OpenRouter key
                    return None
                self._openrouter_client = OpenAI(
                    base_url=(
                        "https://openrouter.ai/api/v1"
                    ),
                    api_key=api_key
                )
            except ImportError:
                raise ImportError(
                    "openai not installed: pip install openai"
                )
        return self._openrouter_client

    def complete(
        self,
        task: str,
        messages: list,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Complete a task using the appropriate model.

        Args:
            task: Task name from MODEL_CONFIG
            messages: Chat messages list
            temperature: Override temperature
            max_tokens: Override max tokens

        Returns:
            Model response text
        """
        config = MODEL_CONFIG.get(task, MODEL_CONFIG["router"])
        provider = config["provider"]
        model = config["model"]
        temp = temperature or config.get("temperature", 0.3)
        tokens = max_tokens or config.get("max_tokens", 1024)

        if provider == "groq":
            return self._call_groq(
                model, messages, temp, tokens
            )
        elif provider == "openrouter":
            result = self._call_openrouter(
                model, messages, temp, tokens
            )
            if result:
                return result
            # Fallback to Groq if OpenRouter fails
            fallback_model = "llama-3.1-8b-instant"
            return self._call_groq(
                fallback_model, messages, temp, tokens
            )
        else:
            return self._call_groq(
                "llama-3.1-8b-instant",
                messages, temp, tokens
            )

    def _call_groq(
        self,
        model: str,
        messages: list,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Call Groq API with decommissioned model fallback."""
        # Fix decommissioned models
        model_replacements = {
            "llama-3.1-70b-versatile": "llama-3.3-70b-versatile",
            "llama-3.1-70b": "llama-3.3-70b-versatile",
            "mixtral-8x7b-32768": "llama-3.1-8b-instant"
        }
        model = model_replacements.get(model, model)

        try:
            client = self.get_groq_client()
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content

        except Exception as e:
            error_str = str(e)
            if "decommissioned" in error_str.lower():
                # Try with 8b fallback
                try:
                    client = self.get_groq_client()
                    response = client.chat.completions.create(
                        model="llama-3.1-8b-instant",
                        messages=messages,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                    return response.choices[0].message.content
                except Exception as e2:
                    raise RuntimeError(f"Groq fallback failed: {e2}")
            elif "rate_limit" in error_str.lower():
                return self._handle_rate_limit(
                    messages, temperature, max_tokens
                )
            raise RuntimeError(f"Groq API error: {e}")
    def _call_openrouter(
        self,
        model: str,
        messages: list,
        temperature: float,
        max_tokens: int
    ) -> Optional[str]:
        """Call OpenRouter API."""
        try:
            client = self.get_openrouter_client()
            if not client:
                return None

            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                extra_headers={
                    "HTTP-Referer": (
                        "https://edumentor-ai.streamlit.app"
                    ),
                    "X-Title": "EduMentor AI"
                }
            )
            return response.choices[0].message.content

        except Exception as e:
            print(f"⚠️ OpenRouter error: {e}, using Groq")
            return None

    def _handle_rate_limit(
        self,
        messages: list,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Handle rate limit by using smaller model."""
        import time
        time.sleep(2)
        try:
            client = self.get_groq_client()
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                temperature=temperature,
                max_tokens=min(max_tokens, 512)
            )
            return response.choices[0].message.content
        except Exception as e:
            return (
                "I'm experiencing high load. "
                "Please try again in a moment."
            )

    def get_model_info(self, task: str) -> Dict[str, Any]:
        """Get model info for a task."""
        return MODEL_CONFIG.get(task, {})
    