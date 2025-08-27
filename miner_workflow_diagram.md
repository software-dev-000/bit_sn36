# Miner Workflow Diagram - Task Solving Process

## Overview
This diagram illustrates the complete workflow of a miner in the AutoPPIA Web Agents Subnet, focusing on how it processes and solves tasks received from validators.

```mermaid
graph TD
    %% Validator sends task
    A[Validator] -->|TaskSynapse| B[Miner Node]
    
    %% Miner receives task
    B --> C{Receive TaskSynapse}
    C -->|prompt, url, html, screenshot| D[Task Object Creation]
    
    %% Task preparation
    D --> E[Task.prepare_for_agent]
    E --> F[Task with web_agent_id]
    
    %% Web Agent processing
    F --> G[ApifiedWebAgent.solve_task]
    G --> H{Agent Type}
    H -->|Apified Agent| I[HTTP POST to /solve_task]
    H -->|Random Agent| J[RandomClickerWebAgent]
    
    %% External agent processing
    I --> K[External Web Agent Service]
    K --> L[Task Analysis & Planning]
    L --> M[Action Generation]
    M --> N[Return JSON Response]
    
    %% Response processing
    N --> O[Parse Response JSON]
    O --> P[Rebuild Actions]
    P --> Q[BaseAction.create_action]
    Q --> R[TaskSolution Creation]
    
    %% Action types
    R --> S[Action Types]
    S --> T1[ClickAction]
    S --> T2[TypeAction]
    S --> T3[NavigateAction]
    S --> T4[WaitAction]
    S --> T5[ScrollAction]
    S --> T6[SelectAction]
    S --> T7[UploadAction]
    S --> T8[CustomAction]
    
    %% Task solution preparation
    T1 --> U[TaskSolution]
    T2 --> U
    T3 --> U
    T4 --> U
    T5 --> U
    T6 --> U
    T7 --> U
    T8 --> U
    
    U --> V[replace_web_agent_id]
    V --> W[Final Actions List]
    
    %% Return to validator
    W --> X[Assign to synapse.actions]
    X --> Y[Return TaskSynapse to Validator]
    
    %% Error handling
    C -->|Error| Z[Exception Handling]
    Z --> AA[Log Error]
    AA --> BB[Return Empty Actions]
    BB --> Y
    
    %% Stats tracking
    Y --> CC[MinerStats.log_feedback]
    CC --> DD[Update Statistics]
    DD --> EE[avg_score, avg_execution_time]
    
    %% Styling
    classDef validator fill:#e1f5fe
    classDef miner fill:#f3e5f5
    classDef agent fill:#e8f5e8
    classDef action fill:#fff3e0
    classDef error fill:#ffebee
    
    class A validator
    class B,C,D,E,F miner
    class G,H,I,J,K,L,M,N agent
    class S,T1,T2,T3,T4,T5,T6,T7,T8 action
    class Z,AA,BB error
```

## Detailed Process Flow

### 1. Task Reception
- **Input**: `TaskSynapse` from validator containing:
  - `prompt`: Natural language task description
  - `url`: Target website URL
  - `html`: Page HTML content (optional)
  - `screenshot`: Base64 encoded screenshot (optional)
  - `version`: Protocol version for compatibility

### 2. Task Object Creation
```python
task = Task(
    prompt=synapse.prompt,
    url=synapse.url,
    html=synapse.html,
    screenshot=synapse.screenshot,
)
task_for_agent = task.prepare_for_agent(str(self.uid))
```

### 3. Web Agent Processing
The miner uses one of two agent types:

#### ApifiedWebAgent (Primary)
- Makes HTTP POST request to external service
- Endpoint: `http://{host}:{port}/solve_task`
- Sends task data as JSON
- Receives action sequence in response

#### RandomClickerWebAgent (Fallback)
- Generates random actions for testing
- Used when `USE_APIFIED_AGENT = False`

### 4. Action Generation
The external web agent analyzes the task and generates a sequence of actions:

#### Supported Action Types:
- **ClickAction**: Click elements by selector or coordinates
- **TypeAction**: Input text into form fields
- **NavigateAction**: Navigate to URLs
- **WaitAction**: Wait for conditions or time
- **ScrollAction**: Scroll page content
- **SelectAction**: Select options from dropdowns
- **UploadAction**: Upload files
- **CustomAction**: Custom JavaScript execution

#### Action Structure:
```python
{
    "type": "ClickAction",
    "selector": {
        "type": "attributeValueSelector",
        "attribute": "id",
        "value": "login-button"
    }
}
```

### 5. Response Processing
- Parse JSON response from external agent
- Rebuild `BaseAction` objects using `BaseAction.create_action`
- Create `TaskSolution` with actions and web_agent_id
- Replace placeholder `<web_agent_id>` with actual miner UID

### 6. Return to Validator
- Assign processed actions to `synapse.actions`
- Return `TaskSynapse` to validator for evaluation
- Track execution time and statistics

### 7. Statistics Tracking
The miner maintains performance metrics:
- Number of tasks processed
- Average score received
- Average execution time
- Success/failure rates

## Key Components

### Miner Class (`neurons/miner.py`)
- Inherits from `BaseMinerNeuron`
- Handles `TaskSynapse` and `TaskFeedbackSynapse`
- Manages web agent lifecycle
- Tracks performance statistics

### Web Agent Interface (`IWebAgent`)
- Abstract base class for all web agents
- Defines `solve_task` method contract
- Ensures consistent input/output format

### Task Data Structures
- **Task**: Contains task description, URL, HTML, tests
- **TaskSolution**: Contains generated actions and metadata
- **BaseAction**: Abstract base for all action types

### Error Handling
- Graceful handling of external agent failures
- Fallback to empty action lists
- Comprehensive logging for debugging

## Performance Considerations

### Timeout Management
- Default timeout: 180 seconds for external agent calls
- Configurable via `AGENT_TIMEOUT` setting
- Automatic fallback on timeout

### Action Limits
- Maximum 15 actions per task solution
- Prevents excessive action sequences
- Optimizes evaluation performance

### Caching
- Optional solution caching for repeated tasks
- Reduces redundant processing
- Improves response times

## Integration Points

### Validator Communication
- Receives tasks via Bittensor network
- Returns solutions through synapse protocol
- Handles version compatibility checks

### External Agent Services
- HTTP-based communication
- JSON request/response format
- Stateless interaction model

### Blockchain Integration
- Bittensor metagraph for network state
- Weight updates based on performance
- Hotkey-based authentication
