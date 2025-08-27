# How Validator Creates Challenges for Miners

## Overview
The validator creates challenges by generating tasks from predefined demo web projects and sending them to miners in the form of `TaskSynapse` objects. Here's the complete process:

## 1. Challenge Creation Process

### **Step 1: Task Generation Pipeline**
```python
# Validator generates tasks using TaskGenerationPipeline
async def generate_tasks_limited_use_cases(
    project: WebProject,
    total_tasks: int,
    prompts_per_use_case: int,
    num_use_cases: int,
) -> list[Task]:
```

### **Step 2: Demo Web Projects Available**
The validator uses 7 different demo web projects:

1. **Cinema Project** (`cinema_1`) - Movie booking and management
2. **Books Project** (`books_2`) - Book store and management  
3. **OmniZone Project** (`omnizone_3`) - E-commerce platform
4. **Dining Project** (`dining_4`) - Restaurant booking system
5. **CRM Project** (`crm_5`) - Customer relationship management
6. **AutoMail Project** (`automail_6`) - Email management system
7. **Lodge Project** (`lodge_8`) - Hotel booking system

### **Step 3: Use Cases Per Project**
Each project has multiple use cases. For example, the Cinema project includes:

- **REGISTRATION**: Create new user accounts
- **LOGIN**: Authenticate existing users
- **LOGOUT**: End user sessions
- **FILM_DETAIL**: View movie details
- **SEARCH_FILM**: Search for movies
- **FILTER_FILM**: Filter movies by criteria
- **ADD_FILM**: Add new movies (admin)
- **EDIT_FILM**: Edit existing movies
- **DELETE_FILM**: Remove movies
- **ADD_COMMENT**: Add comments to movies
- **EDIT_USER**: Edit user profiles
- **CONTACT**: Send contact messages

## 2. Task Generation Process

### **Global Task Generation**
```python
# For each use case, generate multiple prompts
global_tasks = await self.global_pipeline.generate(
    prompts_per_use_case=self.task_config.prompts_per_use_case, 
    num_use_cases=self.task_config.num_use_cases
)
```

### **Prompt Generation with Constraints**
Each use case has:
- **Constraints Generator**: Creates specific criteria (e.g., "director not_equals Robert Zemeckis AND year greater_than 2010")
- **Replace Functions**: Substitutes placeholders with actual data
- **Examples**: Template prompts that get customized

### **Example: Login Use Case**
```python
LOGIN_USE_CASE = UseCase(
    name="LOGIN",
    description="The user fills out the login form and logs in successfully.",
    event=LoginEvent,
    constraints_generator=generate_login_constraints,
    examples=[
        {
            "prompt": "Login for the following username:<username> and password:<password>",
            "prompt_for_task_generation": "Login for the following username:<username> and password:<password>",
        },
        # ... more examples
    ],
)
```

## 3. Challenge Structure Sent to Miners

### **TaskSynapse Object**
```python
task_synapse = TaskSynapse(
    prompt=task.prompt,        # Generated natural language instruction
    url=task.url,             # Target website URL
    html="",                  # Page HTML (usually empty for demo sites)
    screenshot="",            # Base64 screenshot (usually empty)
    actions=[],               # Empty initially - miner must fill this
)
```

### **Example Generated Challenges**

#### **Cinema Project - Login Task**
```json
{
  "prompt": "Login with a specific username:john_doe and password:secure123",
  "url": "http://localhost:3000",
  "html": "",
  "screenshot": "",
  "actions": []
}
```

#### **Books Project - Search Task**
```json
{
  "prompt": "Search for books by author 'J.K. Rowling' and add 'Harry Potter and the Philosopher's Stone' to cart",
  "url": "http://localhost:3001",
  "html": "",
  "screenshot": "",
  "actions": []
}
```

#### **CRM Project - Contact Task**
```json
{
  "prompt": "Create a new contact with name 'John Smith', email 'john@example.com', and phone '555-0123'",
  "url": "http://localhost:3004",
  "html": "",
  "screenshot": "",
  "actions": []
}
```

## 4. Task Distribution Strategy

### **Even Distribution Across Projects**
```python
# Split tasks evenly across all demo projects
task_distribution = _split_tasks_evenly(
    NUMBER_OF_PROMPTS_PER_FORWARD, num_projects
)
```

### **Random Miner Selection**
```python
# Choose random subset of miners for each task
miner_uids = get_random_uids(validator, k=SAMPLE_SIZE)
```

### **Interleaved Processing**
```python
# Process tasks from different projects in interleaved order
for task in _interleave(*all_tasks):
    if processed >= NUMBER_OF_PROMPTS_PER_FORWARD:
        break
    # Process task...
```

## 5. Challenge Complexity Levels

### **Simple Tasks**
- Single action tasks (click, navigate)
- Basic form filling
- Simple searches

### **Medium Complexity**
- Multi-step workflows
- Login + action combinations
- Form submissions with validation

### **Complex Tasks**
- Multi-page workflows
- Conditional logic required
- Data manipulation and validation

## 6. Expected Miner Response

### **Successful Response Structure**
```json
{
  "prompt": "Original prompt",
  "url": "Original URL",
  "html": "Original HTML",
  "screenshot": "Original screenshot",
  "actions": [
    {
      "type": "NavigateAction",
      "url": "http://localhost:3000"
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "href",
        "value": "/login"
      }
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "name",
        "value": "username"
      },
      "text": "john_doe"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "name",
        "value": "password"
      },
      "text": "secure123"
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "type",
        "value": "submit"
      }
    }
  ]
}
```

## 7. Scoring and Evaluation

### **Evaluation Criteria**
1. **Correctness**: Actions must achieve the task goal
2. **Completeness**: All requirements must be addressed
3. **Efficiency**: Minimal number of actions
4. **Reliability**: Robust selectors and timing
5. **Format Compliance**: Proper JSON structure

### **Reward Calculation**
```python
rewards, test_results_matrices, evaluation_results = await get_rewards_with_details(
    validator,
    web_project=web_project,
    task=task,
    task_solutions=task_solutions,
    execution_times=execution_times,
    time_weight=TIME_WEIGHT,
    min_correct_format_score=MIN_SCORE_FOR_CORRECT_FORMAT,
    min_response_reward=MIN_RESPONSE_REWARD,
    invalid_version_responders=invalid_version_responders,
    efficiency_weight=EFFICIENCY_WEIGHT,
)
```

## 8. Key Insights for Miners

### **What Makes a Good Response:**
1. **Understand the Context**: Each project has specific UI patterns
2. **Follow Natural Workflows**: Login before actions, proper navigation
3. **Use Reliable Selectors**: Prefer IDs, names, over XPath
4. **Handle Timing**: Add appropriate waits for dynamic content
5. **Be Precise**: Use exact text and values from the prompt

### **Common Pitfalls:**
1. **Missing Authentication**: Forgetting to login when required
2. **Wrong Selectors**: Using unreliable element identification
3. **Incomplete Actions**: Not addressing all prompt requirements
4. **Poor Timing**: Not waiting for page loads or dynamic content
5. **Format Errors**: Invalid JSON structure or action types

This comprehensive understanding of the challenge creation process should help miners develop more effective strategies for generating high-quality responses.
