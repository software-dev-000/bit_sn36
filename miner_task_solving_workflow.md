# Miner Task Solving Workflow - Core Process

## Simplified Workflow Diagram

```mermaid
sequenceDiagram
    participant V as Validator
    participant M as Miner
    participant EA as External Agent
    participant S as Statistics

    V->>M: TaskSynapse (prompt, url, html, screenshot)
    Note over M: 1. Create Task object
    Note over M: 2. Prepare task with web_agent_id
    
    M->>EA: HTTP POST /solve_task
    Note over EA: 3. Analyze task & generate actions
    
    EA-->>M: JSON Response (actions array)
    Note over M: 4. Parse & rebuild BaseAction objects
    Note over M: 5. Create TaskSolution
    
    M->>M: replace_web_agent_id
    Note over M: 6. Replace placeholders with actual UID
    
    M-->>V: TaskSynapse with actions
    Note over V: 7. Validator evaluates actions
    
    V->>M: TaskFeedbackSynapse (score, execution_time)
    M->>S: Update statistics
```

## Core Process Steps

### 1. **Task Reception**
```
Input: TaskSynapse
- prompt: "Click the login button and enter credentials"
- url: "https://example.com/login"
- html: "<html>...</html>"
- screenshot: "base64_encoded_image"
```

### 2. **Task Preparation**
```python
task = Task(prompt=synapse.prompt, url=synapse.url, ...)
task_for_agent = task.prepare_for_agent(str(self.uid))
```

### 3. **External Agent Processing**
```python
# HTTP POST to external service
response = await session.post(f"{base_url}/solve_task", json=task.clean_task)
```

### 4. **Action Generation**
The external agent returns a sequence of actions:
```json
{
  "actions": [
    {
      "type": "ClickAction",
      "selector": {"type": "attributeValueSelector", "attribute": "id", "value": "login-btn"}
    },
    {
      "type": "TypeAction", 
      "selector": {"type": "attributeValueSelector", "attribute": "name", "value": "username"},
      "text": "user@example.com"
    }
  ],
  "web_agent_id": "miner_123"
}
```

### 5. **Action Processing**
```python
# Rebuild BaseAction objects
actions = [BaseAction.create_action(action) for action in actions_data]
task_solution = TaskSolution(task_id=task.id, actions=actions, web_agent_id=web_agent_id)
```

### 6. **Return Solution**
```python
synapse.actions = task_solution.replace_web_agent_id
return synapse  # Back to validator
```

## Key Data Flow

```
TaskSynapse → Task → External Agent → JSON Response → BaseAction Objects → TaskSolution → TaskSynapse
```

## Action Types Generated

| Action Type | Purpose | Example |
|-------------|---------|---------|
| `ClickAction` | Click elements | Click login button |
| `TypeAction` | Input text | Enter username/password |
| `NavigateAction` | Navigate to URL | Go to dashboard |
| `WaitAction` | Wait for conditions | Wait for page load |
| `ScrollAction` | Scroll page | Scroll to bottom |
| `SelectAction` | Select options | Choose from dropdown |
| `UploadAction` | Upload files | Upload document |
| `CustomAction` | Custom JS | Execute script |

## Error Handling

- **External Agent Failure**: Return empty actions list
- **Timeout**: Default 180s timeout with fallback
- **Invalid Response**: Graceful degradation to empty actions
- **Network Issues**: Retry logic with exponential backoff

## Performance Metrics

The miner tracks:
- **Execution Time**: How long task solving takes
- **Success Rate**: Percentage of successful tasks
- **Average Score**: Mean score from validator feedback
- **Task Count**: Total number of tasks processed
