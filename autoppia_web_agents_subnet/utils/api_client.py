import os
from dotenv import load_dotenv
import bittensor as bt
from openai import OpenAI
from typing import Optional
import time

load_dotenv()

class OpenRouterClient:
    """
    Centralized OpenRouter API client for MIID subnet.
    
    This class provides a consistent interface for interacting with the OpenRouter API
    across both miners and validators.
    """
    
    # DEFAULT_MODEL = "meta-llama/llama-3.3-70b-instruct"
    # DEFAULT_MODEL = "google/gemini-2.5-flash"
    # DEFAULT_MODEL = "anthropic/claude-sonnet-4"
    # DEFAULT_MODEL = "openai/gpt-4o"
    # DEFAULT_MODEL = "x-ai/grok-4"
    DEFAULT_MODEL = "moonshotai/kimi-k2"
    # DEFAULT_MODEL = "openai/gpt-5"
    # DEFAULT_MODEL = "openai/gpt-5-mini"
    # DEFAULT_MODEL = "openai/gpt-5-nano"
    # DEFAULT_MODEL = "perplexity/sonar-deep-research"
    # DEFAULT_MODEL = "tngtech/deepseek-r1t2-chimera"

    BASE_URL = "https://openrouter.ai/api/v1"
    
    def __init__(self, model: str = None):
        """
        Initialize the OpenRouter API client.
        
        Args:
            api_key: Optional API key. If not provided, will try to get from environment
            model: Optional model name. If not provided, will use default
        """
        # Get API key from parameter or environment
        self.api_key = os.getenv("OPEN_ROUTER_API_KEY")
        if not self.api_key:
            raise RuntimeError("OPEN_ROUTER_API_KEY environment variable not set and no api_key provided")
        
        # Set model
        # print(f"[API_CLIENT]  OPEN_ROUTER_API_KEY: {self.api_key}  ")
        self.model = model or self.DEFAULT_MODEL
        
        # Initialize the async client
        self.client = OpenAI(
            base_url=self.BASE_URL,
            api_key=self.api_key,
        )
        
        print(f"[API_CLIENT] OpenRouter API client initialized with model: {self.model}")
    
    def generate_response(
        self, 
        prompt: str, 
        temperature: float = 0.7,
        model: Optional[str] = None
    ) -> str:
        """
        Generate a response from the OpenRouter API.
        
        Args:
            prompt: The prompt to send to the model
            max_tokens: Maximum number of tokens to generate
            temperature: Temperature for response generation
            model: Optional model override for this request
            
        Returns:
            The generated response as a string
            
        Raises:
            Exception: If there's an error communicating with the API
        """
        try:
            # print(f"[API_CLIENT]  starting LLM API request  ")
            start_time = time.time()
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=[{
                    'role': 'user',
                    'content': prompt,
                }],
                temperature=temperature
            )
            end_time = time.time()
            print(f"[API_CLIENT] LLM API request completed in {end_time - start_time} seconds ")
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenRouter API query failed: {str(e)}")
            raise
    
    def get_model(self) -> str:
        """Get the current model name."""
        return self.model
    
    def set_model(self, model: str):
        """Set a new model name."""
        self.model = model
        print(f"Model changed to: {self.model}")


def create_openrouter_client(model: str = None) -> OpenRouterClient:
    """
    Factory function to create an OpenRouter client with configuration.
    
    Args:
        config: Optional configuration object that may contain model_name
        
    Returns:
        Configured OpenRouterClient instance
    """
    # Get model from config if available
    if model:
        return OpenRouterClient(model)
    else:
        return OpenRouterClient() 