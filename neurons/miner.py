# The MIT License (MIT)
#
# Copyright © 2024 Autoppia
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
# documentation files (the “Software”), to deal in the Software without restriction, including without limitation
# the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
# and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all copies or substantial portions of
# the Software.
#
# THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
# THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL
# THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
# DEALINGS IN THE SOFTWARE.

import time
import typing
from typing import List

import bittensor as bt

from autoppia_web_agents_subnet.base.miner import BaseMinerNeuron
from autoppia_web_agents_subnet.protocol import (
    TaskSynapse,
    TaskFeedbackSynapse,
    SetOperatorEndpointSynapse,
)
from autoppia_web_agents_subnet.utils.logging import ColoredLogger
from autoppia_web_agents_subnet.miner.stats import MinerStats
from autoppia_web_agents_subnet.utils.config import config
from autoppia_web_agents_subnet.utils.api_client import create_openrouter_client
from typing import Tuple

from autoppia_iwa.src.bootstrap import AppBootstrap
from autoppia_iwa.src.data_generation.domain.classes import Task
from autoppia_iwa.src.execution.actions.base import BaseAction
# Original web agent imports (commented for LLM approach)
# from autoppia_iwa.src.web_agents.random.agent import RandomClickerWebAgent
# from autoppia_iwa.src.web_agents.apified_agent import ApifiedWebAgent
from autoppia_iwa.config.config import (
    # AGENT_HOST,
    # AGENT_NAME,
    # AGENT_PORT,
    # USE_APIFIED_AGENT,
    OPERATOR_ENDPOINT,
)

# Additional imports for LLM approach
import json
import os

# from autoppia_web_agents_subnet.utils.weights_version import is_version_in_range


class Miner(BaseMinerNeuron):
    """
    Miner neuron class. Inherits from BaseMinerNeuron. We override:
      - forward(): handles TaskSynapse
      - forward_feedback(): handles TaskFeedbackSynapse
      - forward_set_organic_endpoint(): sets Operator Endpoint
      - blacklist*(): unify into _common_blacklist
      - priority*(): unify into _common_priority
    """

    def __init__(self, config=None):
        super(Miner, self).__init__(config=config)
        
        # Original web agent initialization (commented for LLM approach)
        # self.agent = (
        #     ApifiedWebAgent(name=AGENT_NAME, host=AGENT_HOST, port=AGENT_PORT)
        #     if USE_APIFIED_AGENT
        #     else RandomClickerWebAgent(is_random=False)
        # )
        
        # Initialize LLM client for action generation
        self.llm_client = create_openrouter_client()
        
        self.miner_stats = MinerStats()
        self.load_state()

    def show_actions(self, actions: List[BaseAction]) -> None:
        """
        Pretty-prints the list of actions in a more readable format.
        """
        if not actions:
            bt.logging.warning("No actions to log.")
            return

        bt.logging.info("Actions sent: ")
        for i, action in enumerate(actions, 1):
            action_attrs = vars(action)
            ColoredLogger.info(
                f"    {i}. {action.type}: {action_attrs}",
                ColoredLogger.GREEN,
            )
            bt.logging.info(f"  {i}. {action.type}: {action_attrs}")

    async def generate_actions_with_llm(self, task: Task) -> List[BaseAction]:
        """
        Generate actions using LLM approach instead of external web agent.
        
        Args:
            task: The task object containing prompt, URL, HTML, etc.
            
        Returns:
            List of BaseAction objects
        """
        try:
            # Analyze task context
            project_context, use_case = self.analyze_task_context(task)
            
            # Prepare the comprehensive system prompt with context
            system_prompt = self.get_system_prompt(project_context, use_case)
            
            # Prepare the user prompt with task data
            user_prompt = self.get_user_prompt(task)
            
            # Combine system and user prompts
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            
            bt.logging.info("Generating actions using LLM...")
            
            # Call LLM to generate actions
            response = self.llm_client.generate_response(
                prompt=full_prompt,
                temperature=0.1  # Low temperature for consistent, precise responses
            )
            
            bt.logging.info(f"LLM response received: {len(response)} characters")
            
            # Parse JSON response
            try:
                actions_data = json.loads(response)
                if not isinstance(actions_data, list):
                    bt.logging.error("LLM response is not a JSON array")
                    return []
                
                # Convert to BaseAction objects
                actions = []
                for action_data in actions_data:
                    try:
                        action = BaseAction.create_action(action_data)
                        actions.append(action)
                    except Exception as e:
                        bt.logging.warning(f"Failed to create action from {action_data}: {e}")
                
                bt.logging.info(f"Successfully generated {len(actions)} actions")
                return actions
                
            except json.JSONDecodeError as e:
                bt.logging.error(f"Failed to parse LLM response as JSON: {e}")
                bt.logging.error(f"Raw response: {response[:500]}...")
                return []
                
        except Exception as e:
            bt.logging.error(f"Error generating actions with LLM: {e}")
            return []

    def get_system_prompt(self, project_context: str = None, use_case: str = None) -> str:
        """
        Get the comprehensive system prompt for LLM action generation with project and use case context.
        """
        base_prompt = '''You are an expert Web Automation Agent that generates precise action sequences to complete web tasks. Your goal is to analyze a given task and produce a JSON array of actions that will successfully complete the task and achieve the highest possible validation score.

## Action Types Available:
- NavigateAction: Navigate to URLs
- ClickAction: Click elements (by selector or coordinates)
- TypeAction: Input text into form fields
- WaitAction: Wait for conditions or time delays
- ScrollAction: Scroll page content
- SelectAction: Select dropdown options
- UploadAction: Upload files
- CustomAction: Execute JavaScript

## Selector Types (in order of reliability):
1. attributeValueSelector: {"type": "attributeValueSelector", "attribute": "id", "value": "element-id"}
2. tagContainsSelector: {"type": "tagContainsSelector", "value": "Button Text"}
3. xpathSelector: {"type": "xpathSelector", "value": "//button[@class='submit']"}

## Critical Rules:
1. ALWAYS start with NavigateAction to the target URL
2. Use most reliable selectors (ID > name > class > text)
3. Include exact data as specified in prompt
4. Add WaitAction after navigation and form submissions
5. Follow logical user workflow
6. Address every requirement in the prompt
7. Output ONLY valid JSON array, no explanations

7. Output ONLY valid JSON array, no explanations

## Scoring Factors:
- Complete task execution: +1.0
- Correct selectors: +0.3
- Proper sequence: +0.2
- Appropriate waits: +0.1
- Exact data input: +0.2

## Common Penalties:
- Wrong selectors: -0.3
- Missing actions: -0.2 each
- Incorrect data: -0.2 each
- Missing waits: -0.1

## Action Generation Process:
1. **Task Analysis**: Break down the prompt into atomic requirements
2. **Element Identification**: Find the most reliable selectors for each interaction
3. **Sequence Planning**: Design logical flow following user behavior patterns
4. **Error Prevention**: Include appropriate waits and fallback strategies
5. **Validation Optimization**: Ensure all requirements are precisely addressed

## Selector Reliability Hierarchy:
1. **ID attributes** (most reliable): `{"attribute": "id", "value": "unique-id"}`
2. **Name attributes** (forms): `{"attribute": "name", "value": "field-name"}`
3. **Type attributes** (buttons): `{"attribute": "type", "value": "submit"}`
4. **Unique classes**: `{"attribute": "class", "value": "specific-class"}`
5. **Text content**: `{"type": "tagContainsSelector", "value": "Button Text"}`
6. **XPath** (last resort): `{"type": "xpathSelector", "value": "//element[@attr='value']"}`

## Advanced Patterns:

### Multi-step Authentication:
```json
[
  {"type": "NavigateAction", "url": "site.com"},
  {"type": "ClickAction", "selector": {"type": "attributeValueSelector", "attribute": "href", "value": "/login"}},
  {"type": "WaitAction", "condition": "page_loaded", "timeout": 2000},
  {"type": "TypeAction", "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "email"}, "text": "user@example.com"},
  {"type": "TypeAction", "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "password"}, "text": "password123"},
  {"type": "ClickAction", "selector": {"type": "attributeValueSelector", "attribute": "type", "value": "submit"}},
  {"type": "WaitAction", "condition": "page_loaded", "timeout": 3000}
]
```

### Search and Selection:
```json
[
  {"type": "NavigateAction", "url": "site.com"},
  {"type": "TypeAction", "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "search"}, "text": "search term"},
  {"type": "ClickAction", "selector": {"type": "attributeValueSelector", "attribute": "type", "value": "submit"}},
  {"type": "WaitAction", "condition": "page_loaded", "timeout": 3000},
  {"type": "ClickAction", "selector": {"type": "tagContainsSelector", "value": "specific result"}}
]
```

### Form Completion:
```json
[
  {"type": "NavigateAction", "url": "site.com/form"},
  {"type": "TypeAction", "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "firstName"}, "text": "John"},
  {"type": "TypeAction", "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "lastName"}, "text": "Doe"},
  {"type": "TypeAction", "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "email"}, "text": "john@example.com"},
  {"type": "SelectAction", "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "country"}, "value": "USA"},
  {"type": "ClickAction", "selector": {"type": "attributeValueSelector", "attribute": "type", "value": "submit"}}
]
```

## Optimization Strategies:
- **Minimize actions**: Combine steps where possible
- **Maximize reliability**: Use the strongest selectors available
- **Handle timing**: Add waits after navigation and dynamic content
- **Be explicit**: Use exact text and values from the prompt
- **Stay focused**: Only include actions that directly serve the task

## Critical Success Factors:
1. **Completeness**: Address every requirement in the prompt
2. **Accuracy**: Use correct selectors and exact data
3. **Efficiency**: Minimal actions while being thorough
4. **Reliability**: Robust selectors that won't fail
5. **Logic**: Natural user workflow progression

'''
        
        # Add project-specific context
        if project_context:
            base_prompt += f"\n\n## PROJECT CONTEXT:\n{project_context}"
        
        # Add use case specific context
        if use_case:
            base_prompt += f"\n\n## USE CASE CONTEXT:\n{use_case}"
        
        base_prompt += '''

## Critical Success Factors:
1. **Completeness**: Address every requirement in the prompt
2. **Accuracy**: Use correct selectors and exact data
3. **Efficiency**: Minimal actions while being thorough
4. **Reliability**: Robust selectors that won't fail
5. **Logic**: Natural user workflow progression
'''
        
        return base_prompt

    def analyze_task_context(self, task: Task) -> Tuple[str, str]:
        """
        Analyze the task to identify project type and use case.
        
        Returns:
            Tuple of (project_context, use_case)
        """
        prompt_lower = task.prompt.lower()
        url = task.url.lower()
        
        # Identify project based on URL port or content
        project_context = "Generic Web Application"
        if ":3000" in url or "cinema" in url:
            project_context = self.get_cinema_context()
        elif ":3001" in url or "book" in url:
            project_context = self.get_books_context()
        elif ":3002" in url or "omnizone" in url:
            project_context = self.get_omnizone_context()
        elif ":3003" in url or "dining" in url:
            project_context = self.get_dining_context()
        elif ":3004" in url or "crm" in url:
            project_context = self.get_crm_context()
        elif ":3005" in url or "mail" in url:
            project_context = self.get_automail_context()
        elif ":3006" in url or "lodge" in url:
            project_context = self.get_lodge_context()
        
        # Identify use case based on prompt keywords
        use_case = self.identify_use_case(prompt_lower)
        
        return project_context, use_case
    
    def get_cinema_context(self) -> str:
        return '''**CINEMA PROJECT (Autoppia Cinema)**
- Movie booking and management platform
- Common elements: movie cards, search bars, login forms
- Navigation: Home → Movies → Details → Booking
- Login required for: booking, comments, profile management
- Key selectors likely include: movie titles, director names, genre filters
- Typical workflow: Browse → Search/Filter → View Details → Book/Comment'''
    
    def get_books_context(self) -> str:
        return '''**BOOKS PROJECT (Book Store)**
- Online bookstore with search and purchase functionality
- Common elements: book listings, author filters, shopping cart
- Navigation: Home → Search → Book Details → Cart → Checkout
- Login required for: purchases, reviews, account management
- Key selectors: book titles, author names, price filters, cart buttons
- Typical workflow: Search → Filter → Add to Cart → Checkout'''
    
    def get_omnizone_context(self) -> str:
        return '''**OMNIZONE PROJECT (E-commerce Platform)**
- Multi-category e-commerce platform
- Common elements: product grids, category filters, shopping features
- Navigation: Home → Categories → Products → Cart → Checkout
- Login required for: purchases, reviews, account management
- Key selectors: product names, category filters, price ranges
- Typical workflow: Browse → Filter → View Product → Add to Cart'''
    
    def get_dining_context(self) -> str:
        return '''**DINING PROJECT (Restaurant Booking)**
- Restaurant reservation and management system
- Common elements: restaurant listings, booking forms, review sections
- Navigation: Home → Restaurants → Details → Booking
- Login required for: reservations, reviews, account management
- Key selectors: restaurant names, date pickers, time slots
- Typical workflow: Browse → Select Restaurant → Choose Date/Time → Book'''
    
    def get_crm_context(self) -> str:
        return '''**CRM PROJECT (Customer Relationship Management)**
- Business contact and customer management system
- Common elements: contact forms, customer lists, management panels
- Navigation: Dashboard → Contacts → Add/Edit → Management
- Login required for: all CRM functions
- Key selectors: contact fields, search bars, action buttons
- Typical workflow: Login → Navigate to Section → Create/Edit → Save'''
    
    def get_automail_context(self) -> str:
        return '''**AUTOMAIL PROJECT (Email Management)**
- Email management and communication system
- Common elements: inbox, compose forms, contact lists
- Navigation: Inbox → Compose → Contacts → Settings
- Login required for: all email functions
- Key selectors: email fields, recipient inputs, send buttons
- Typical workflow: Login → Compose → Add Recipients → Send'''
    
    def get_lodge_context(self) -> str:
        return '''**LODGE PROJECT (Hotel Booking)**
- Hotel reservation and management system
- Common elements: hotel listings, booking forms, room details
- Navigation: Home → Hotels → Room Details → Booking
- Login required for: bookings, account management
- Key selectors: hotel names, date pickers, room types
- Typical workflow: Search → Filter → Select Hotel → Choose Dates → Book'''
    
    def identify_use_case(self, prompt_lower: str) -> str:
        """Identify the use case based on prompt keywords."""
        if any(word in prompt_lower for word in ['login', 'sign in', 'authenticate', 'log in']):
            return self.get_login_usecase()
        elif any(word in prompt_lower for word in ['register', 'sign up', 'create account']):
            return self.get_registration_usecase()
        elif any(word in prompt_lower for word in ['logout', 'sign out', 'log out']):
            return self.get_logout_usecase()
        elif any(word in prompt_lower for word in ['search', 'find', 'look for']):
            return self.get_search_usecase()
        elif any(word in prompt_lower for word in ['add', 'create', 'new']):
            return self.get_add_usecase()
        elif any(word in prompt_lower for word in ['edit', 'update', 'modify']):
            return self.get_edit_usecase()
        elif any(word in prompt_lower for word in ['delete', 'remove']):
            return self.get_delete_usecase()
        elif any(word in prompt_lower for word in ['contact', 'message', 'email']):
            return self.get_contact_usecase()
        elif any(word in prompt_lower for word in ['book', 'reserve', 'purchase', 'buy']):
            return self.get_booking_usecase()
        elif any(word in prompt_lower for word in ['details', 'view', 'show', 'navigate to']):
            return self.get_details_usecase()
        else:
            return self.get_generic_usecase()
    
    def get_login_usecase(self) -> str:
        return '''**LOGIN USE CASE**
- Required fields: username/email and password
- Common selectors: name="username", name="email", name="password", type="submit"
- Typical flow: Navigate → Find login link → Fill credentials → Submit
- Wait for page load after submission
- Success indicator: redirect to dashboard/home page'''
    
    def get_registration_usecase(self) -> str:
        return '''**REGISTRATION USE CASE**
- Required fields: username, email, password (sometimes confirm password)
- Email must end with @gmail.com for demo sites
- Common selectors: name="username", name="email", name="password"
- Typical flow: Navigate → Find register link → Fill form → Submit
- Wait for confirmation or redirect'''
    
    def get_logout_usecase(self) -> str:
        return '''**LOGOUT USE CASE**
- Usually requires login first
- Look for logout/sign out buttons in navigation or user menu
- Common selectors: text="Logout", text="Sign Out", href="/logout"
- Typical flow: Login → Navigate to logout → Click logout button'''
    
    def get_search_usecase(self) -> str:
        return '''**SEARCH USE CASE**
- Look for search input fields and search buttons
- Common selectors: name="search", placeholder="Search", type="search"
- Typical flow: Navigate → Find search → Enter terms → Submit → Review results
- May require clicking on specific results'''
    
    def get_add_usecase(self) -> str:
        return '''**ADD/CREATE USE CASE**
- Usually requires login first
- Look for "Add", "Create", "New" buttons or links
- Fill required form fields with exact data from prompt
- Common selectors: text="Add", text="Create", text="New"
- Typical flow: Login → Navigate to add section → Fill form → Submit'''
    
    def get_edit_usecase(self) -> str:
        return '''**EDIT/UPDATE USE CASE**
- Usually requires login first
- May need to search/find item before editing
- Look for "Edit", "Update", "Modify" buttons
- Common selectors: text="Edit", class="edit-button"
- Typical flow: Login → Find item → Click edit → Update fields → Save'''
    
    def get_delete_usecase(self) -> str:
        return '''**DELETE/REMOVE USE CASE**
- Usually requires login first
- May need to search/find item before deleting
- Look for "Delete", "Remove" buttons
- May require confirmation
- Common selectors: text="Delete", text="Remove", class="delete-button"'''
    
    def get_contact_usecase(self) -> str:
        return '''**CONTACT USE CASE**
- Fill contact form with name, email, message
- Common selectors: name="name", name="email", name="message"
- Look for "Contact", "Send Message" buttons
- Typical flow: Navigate → Find contact form → Fill fields → Submit'''
    
    def get_booking_usecase(self) -> str:
        return '''**BOOKING/PURCHASE USE CASE**
- Usually requires login first
- May involve selecting dates, quantities, or options
- Look for "Book", "Reserve", "Buy", "Purchase" buttons
- Common selectors: date pickers, quantity selectors, checkout buttons
- Typical flow: Login → Select item → Choose options → Add to cart/book → Checkout'''
    
    def get_details_usecase(self) -> str:
        return '''**DETAILS/VIEW USE CASE**
- Navigate to specific item detail pages
- Look for item names, titles, or "View Details" links
- Common selectors: item titles, "View Details", "Read More"
- Typical flow: Navigate → Find item → Click to view details'''
    
    def get_generic_usecase(self) -> str:
        return '''**GENERIC USE CASE**
- Analyze prompt carefully for specific requirements
- Follow natural user workflow patterns
- Use reliable selectors and include appropriate waits
- Focus on completing all stated objectives'''

    def get_user_prompt(self, task: Task) -> str:
        """
        Generate user prompt with specific task data and context analysis.
        
        Args:
            task: The task object containing all necessary information
            
        Returns:
            Formatted user prompt string
        """
        # Analyze task context
        project_context, use_case = self.analyze_task_context(task)
        
        # Truncate HTML if too long to avoid token limits
        html_content = task.html if task.html else "No HTML provided"
        
        # Extract interactive elements description if available
        interactive_elements = task.interactive_elements if task.interactive_elements else "Not provided"
        
        # Get screenshot description if available
        screenshot_desc = task.screenshot_description if task.screenshot_description else "No screenshot description provided"
        
        # Get relevant data if available
        relevant_data = task.relevant_data if task.relevant_data else {}
        
        user_prompt = f'''## Task to Complete:
{task.prompt}

## Target Website:
{task.url}

{project_context}

{use_case}

## HTML Context (truncated):
{html_content}

## Screenshot Description:
{screenshot_desc}

## Interactive Elements Available:
{interactive_elements}

## Additional Context:
{relevant_data}

---

Analyze this task and generate a complete action sequence. Remember:
1. Start with NavigateAction to {task.url}
2. Use the most reliable selectors from the HTML context
3. Include all data exactly as specified in the task
4. Add appropriate waits after navigation and submissions
5. Complete every requirement mentioned in the task
6. Consider the project context and use case patterns above

Output only the JSON array of actions:'''

        return user_prompt

    async def forward(self, synapse: TaskSynapse) -> TaskSynapse:
        validator_hotkey = getattr(synapse.dendrite, "hotkey", None)
        ColoredLogger.info(
            f"Request Received from validator: {validator_hotkey}",
            ColoredLogger.YELLOW,
        )

        # Checking Weights Version (commented out for now)
        # version_check = is_version_in_range(...)

        try:
            start_time = time.time()

            # Create Task object
            task = Task(
                prompt=synapse.prompt,
                url=synapse.url,
                html=synapse.html,
                screenshot=synapse.screenshot,
            )
            task_for_agent = task.prepare_for_agent(str(self.uid))

            ColoredLogger.info(
                f"Task Prompt: {task_for_agent.prompt}", ColoredLogger.BLUE
            )
            bt.logging.info("Generating actions....")

            # Original web agent approach (commented for LLM approach)
            # task_solution = await self.agent.solve_task(task=task_for_agent)
            # task_solution.web_agent_id = str(self.uid)
            # actions: List[BaseAction] = task_solution.replace_web_agent_id()
            
            # Generate actions using LLM approach
            actions: List[BaseAction] = await self.generate_actions_with_llm(task_for_agent)

            self.show_actions(actions)

            # Assign actions back to the synapse
            synapse.actions = actions

            ColoredLogger.success(
                f"Request completed successfully in {time.time() - start_time:.2f}s",
                ColoredLogger.GREEN,
            )
        except Exception as e:
            bt.logging.error(f"An error occurred on miner forward: {e}")

        return synapse

    async def forward_feedback(
        self, synapse: TaskFeedbackSynapse
    ) -> TaskFeedbackSynapse:
        """
        Endpoint for feedback requests from the validator.
        Logs the feedback, updates MinerStats, and prints a summary.
        """
        ColoredLogger.info("Received feedback", ColoredLogger.GRAY)
        try:
            # Update our MinerStats with the feedback
            self.miner_stats.log_feedback(synapse.score, synapse.execution_time)
            # Print feedback in terminal, including a global stats snapshot
            synapse.print_in_terminal(miner_stats=self.miner_stats)
        except Exception as e:
            ColoredLogger.error(
                "Error occurred while printing in terminal TaskFeedback"
            )
            raise e

        return synapse

    # Renamed method
    async def forward_set_organic_endpoint(
        self, synapse: SetOperatorEndpointSynapse
    ) -> SetOperatorEndpointSynapse:
        """
        Sets the operator endpoint for the given synapse.
        """
        synapse.endpoint = OPERATOR_ENDPOINT
        return synapse

    # ---------------------------------------------------------------------
    # Blacklist logic
    # ---------------------------------------------------------------------
    async def blacklist(self, synapse: TaskSynapse) -> typing.Tuple[bool, str]:
        return await self._common_blacklist(synapse)

    async def blacklist_feedback(
        self, synapse: TaskFeedbackSynapse
    ) -> typing.Tuple[bool, str]:
        return await self._common_blacklist(synapse)

    async def blacklist_set_organic_endpoint(
        self, synapse: SetOperatorEndpointSynapse
    ) -> typing.Tuple[bool, str]:
        return await self._common_blacklist(synapse)

    async def _common_blacklist(
        self,
        synapse: typing.Union[
            TaskSynapse, TaskFeedbackSynapse, SetOperatorEndpointSynapse
        ],
    ) -> typing.Tuple[bool, str]:
        """
        Shared blacklist logic used by forward, feedback, and set_organic_endpoint.
        Returns a tuple: (bool, str).
        """
        if synapse.dendrite is None or synapse.dendrite.hotkey is None:
            bt.logging.warning("Received a request without a dendrite or hotkey.")
            return True, "Missing dendrite or hotkey"

        validator_hotkey = synapse.dendrite.hotkey

        # Ensure hotkey is recognized
        if (
            not self.config.blacklist.allow_non_registered
            and validator_hotkey not in self.metagraph.hotkeys
        ):
            bt.logging.warning(f"Unrecognized hotkey: {validator_hotkey}")
            return True, f"Unrecognized hotkey: {validator_hotkey}"

        uid = self.metagraph.hotkeys.index(validator_hotkey)

        # Optionally force only validators
        if self.config.blacklist.force_validator_permit:
            if not self.metagraph.validator_permit[uid]:
                bt.logging.warning(f"Blacklisted Non-Validator {validator_hotkey}")
                return True, f"Non-validator hotkey: {validator_hotkey}"

        # Check minimum stake
        stake = self.metagraph.S[uid]
        min_stake = self.config.blacklist.minimum_stake_requirement
        if stake < min_stake:
            bt.logging.warning(f"Blacklisted insufficient stake: {validator_hotkey}")
            return (
                True,
                f"Insufficient stake ({stake} < {min_stake}) for {validator_hotkey}",
            )

        return False, f"Hotkey recognized: {validator_hotkey}"

    # ---------------------------------------------------------------------
    # Priority logic
    # ---------------------------------------------------------------------
    async def priority(self, synapse: TaskSynapse) -> float:
        return await self._common_priority(synapse)

    async def priority_feedback(self, synapse: TaskFeedbackSynapse) -> float:
        return await self._common_priority(synapse)

    async def priority_set_organic_endpoint(
        self, synapse: SetOperatorEndpointSynapse
    ) -> float:
        return await self._common_priority(synapse)

    async def _common_priority(
        self,
        synapse: typing.Union[
            TaskSynapse, TaskFeedbackSynapse, SetOperatorEndpointSynapse
        ],
    ) -> float:
        """
        Shared priority logic used by forward, feedback, and set_organic_endpoint.
        Returns a float indicating the priority value.
        """
        if synapse.dendrite is None or synapse.dendrite.hotkey is None:
            bt.logging.warning("Received a request without a dendrite or hotkey.")
            return 0.0

        validator_hotkey = synapse.dendrite.hotkey
        if validator_hotkey not in self.metagraph.hotkeys:
            # Not recognized => zero priority
            return 0.0

        caller_uid = self.metagraph.hotkeys.index(validator_hotkey)
        return float(self.metagraph.S[caller_uid])


if __name__ == "__main__":
    # Miner entrypoint
    app = AppBootstrap()  # Wiring IWA Dependency Injection
    with Miner() as miner:
        while True:
            time.sleep(5)
