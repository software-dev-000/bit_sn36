# Validator Challenges & Expected Miner Responses

## Overview
This document provides real examples of challenges that validators send to miners and the expected responses that would receive high scores.

## Challenge Structure

### **Validator → Miner (TaskSynapse)**
```json
{
  "prompt": "Natural language task description",
  "url": "Target website URL",
  "html": "Page HTML content (optional)",
  "screenshot": "Base64 encoded screenshot (optional)",
  "version": "Protocol version",
  "actions": []  // Empty initially
}
```

### **Miner → Validator (TaskSynapse with Actions)**
```json
{
  "prompt": "Same as received",
  "url": "Same as received", 
  "html": "Same as received",
  "screenshot": "Same as received",
  "version": "Same as received",
  "actions": [
    // Generated action sequence here
  ]
}
```

---

## Example 1: Login Task

### **Challenge from Validator:**
```json
{
  "prompt": "Click on the 'Login' link in the header. Then fill the form with email: employee@employee.com and password: employee, and click on login.",
  "url": "http://localhost:8001/",
  "html": "<html>...<a href='/login'>Login</a>...<input id='id_email'/>...<input id='id_password'/>...<button class='btn-outline-white-primary'>Login</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": []
}
```

### **Expected High-Score Response from Miner:**
```json
{
  "prompt": "Click on the 'Login' link in the header. Then fill the form with email: employee@employee.com and password: employee, and click on login.",
  "url": "http://localhost:8001/",
  "html": "<html>...<a href='/login'>Login</a>...<input id='id_email'/>...<input id='id_password'/>...<button class='btn-outline-white-primary'>Login</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": [
    {
      "type": "NavigateAction",
      "url": "http://localhost:8001/"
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
        "attribute": "id",
        "value": "id_email"
      },
      "text": "employee@employee.com"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "id",
        "value": "id_password"
      },
      "text": "employee"
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "class",
        "value": "btn-outline-white-primary"
      }
    }
  ]
}
```

### **Validation Tests:**
```json
[
  {
    "type": "JudgeBaseOnScreenshot",
    "success_criteria": "The login must be completed."
  }
]
```

---

## Example 2: Movie Search Task

### **Challenge from Validator:**
```json
{
  "prompt": "Search for a movie called 'Interstellar' and open its detail page",
  "url": "http://localhost:8000/",
  "html": "<html>...<input id='search-input' placeholder='Search movies...'/>...<button id='search-btn'>Search</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": []
}
```

### **Expected High-Score Response from Miner:**
```json
{
  "prompt": "Search for a movie called 'Interstellar' and open its detail page",
  "url": "http://localhost:8000/",
  "html": "<html>...<input id='search-input' placeholder='Search movies...'/>...<button id='search-btn'>Search</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": [
    {
      "type": "NavigateAction",
      "url": "http://localhost:8000/"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "id",
        "value": "search-input"
      },
      "text": "Interstellar"
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "id",
        "value": "search-btn"
      }
    },
    {
      "type": "WaitAction",
      "condition": "page_loaded",
      "timeout": 3000
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "tagContainsSelector",
        "value": "Interstellar"
      }
    }
  ]
}
```

### **Validation Tests:**
```json
[
  {
    "type": "CheckEventTest",
    "event_name": "FilmDetailEvent",
    "event_criteria": {
      "movie_name": {
        "value": "Interstellar",
        "operator": "contains"
      }
    }
  }
]
```

---

## Example 3: Book Purchase Task

### **Challenge from Validator:**
```json
{
  "prompt": "Login with username: 'user123' and password: 'pass123', then search for 'The Great Gatsby' and add it to cart",
  "url": "http://localhost:8001/",
  "html": "<html>...<a href='/login'>Login</a>...<input id='username'/>...<input id='password'/>...<input id='search'/>...<button id='add-to-cart'>Add to Cart</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": []
}
```

### **Expected High-Score Response from Miner:**
```json
{
  "prompt": "Login with username: 'user123' and password: 'pass123', then search for 'The Great Gatsby' and add it to cart",
  "url": "http://localhost:8001/",
  "html": "<html>...<a href='/login'>Login</a>...<input id='username'/>...<input id='password'/>...<input id='search'/>...<button id='add-to-cart'>Add to Cart</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": [
    {
      "type": "NavigateAction",
      "url": "http://localhost:8001/"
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
        "attribute": "id",
        "value": "username"
      },
      "text": "user123"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "id",
        "value": "password"
      },
      "text": "pass123"
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "type",
        "value": "submit"
      }
    },
    {
      "type": "WaitAction",
      "condition": "page_loaded",
      "timeout": 2000
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "id",
        "value": "search"
      },
      "text": "The Great Gatsby"
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "id",
        "value": "add-to-cart"
      }
    }
  ]
}
```

### **Validation Tests:**
```json
[
  {
    "type": "CheckEventTest",
    "event_name": "LoginEvent",
    "event_criteria": {
      "username": {
        "value": "user123"
      }
    }
  },
  {
    "type": "CheckEventTest",
    "event_name": "AddToCartEvent",
    "event_criteria": {
      "book_title": {
        "value": "The Great Gatsby",
        "operator": "contains"
      }
    }
  }
]
```

---

## Example 4: Complex Form Submission

### **Challenge from Validator:**
```json
{
  "prompt": "Fill out the contact form with name: 'John Doe', email: 'john@example.com', message: 'Hello World', and submit it",
  "url": "http://localhost:8002/contact",
  "html": "<html>...<form id='contact-form'>...<input name='name'/>...<input name='email'/>...<textarea name='message'/>...<button type='submit'>Send</button>...</form>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": []
}
```

### **Expected High-Score Response from Miner:**
```json
{
  "prompt": "Fill out the contact form with name: 'John Doe', email: 'john@example.com', message: 'Hello World', and submit it",
  "url": "http://localhost:8002/contact",
  "html": "<html>...<form id='contact-form'>...<input name='name'/>...<input name='email'/>...<textarea name='message'/>...<button type='submit'>Send</button>...</form>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": [
    {
      "type": "NavigateAction",
      "url": "http://localhost:8002/contact"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "name",
        "value": "name"
      },
      "text": "John Doe"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "name",
        "value": "email"
      },
      "text": "john@example.com"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "name",
        "value": "message"
      },
      "text": "Hello World"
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

### **Validation Tests:**
```json
[
  {
    "type": "CheckEventTest",
    "event_name": "ContactFormSubmitted",
    "event_criteria": {
      "name": {
        "value": "John Doe"
      },
      "email": {
        "value": "john@example.com"
      },
      "message": {
        "value": "Hello World"
      }
    }
  }
]
```

---

## Example 5: Real-World Google Search

### **Challenge from Validator:**
```json
{
  "prompt": "Find the initial release date for Guardians of the Galaxy Vol. 3 the movie.",
  "url": "https://www.google.com/",
  "html": "<html>...<input name='q'/>...<button type='submit'>Google Search</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": []
}
```

### **Expected High-Score Response from Miner:**
```json
{
  "prompt": "Find the initial release date for Guardians of the Galaxy Vol. 3 the movie.",
  "url": "https://www.google.com/",
  "html": "<html>...<input name='q'/>...<button type='submit'>Google Search</button>...</html>",
  "screenshot": "base64_encoded_screenshot",
  "version": "1.0.0",
  "actions": [
    {
      "type": "NavigateAction",
      "url": "https://www.google.com/"
    },
    {
      "type": "TypeAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "name",
        "value": "q"
      },
      "text": "Guardians of the Galaxy Vol. 3 release date"
    },
    {
      "type": "ClickAction",
      "selector": {
        "type": "attributeValueSelector",
        "attribute": "type",
        "value": "submit"
      }
    },
    {
      "type": "WaitAction",
      "condition": "page_loaded",
      "timeout": 3000
    }
  ]
}
```

### **Validation Tests:**
```json
[
  {
    "type": "FindInHtmlTest",
    "substring": "2023"
  },
  {
    "type": "JudgeBaseOnScreenshot",
    "success_criteria": "The search results should show information about Guardians of the Galaxy Vol. 3 release date"
  }
]
```

---

## Scoring Criteria

### **High Score (1.0) Requirements:**
1. **Complete Task Execution**: All required actions performed
2. **Correct Element Selection**: Accurate selectors used
3. **Proper Action Sequence**: Logical order of operations
4. **Correct Data Input**: Exact values as specified in prompt
5. **Efficient Execution**: Minimal unnecessary actions
6. **Error Handling**: Appropriate waits and checks

### **Partial Score (0.1-0.9) Scenarios:**
- **0.8-0.9**: Most actions correct, minor issues
- **0.5-0.7**: Some actions correct, missing key steps
- **0.1-0.4**: Few actions correct, major omissions
- **0.0**: No actions or completely wrong approach

### **Common Penalties:**
- **Wrong selectors**: -0.3 points
- **Missing actions**: -0.2 per missing action
- **Incorrect data**: -0.2 per wrong value
- **Inefficient sequence**: -0.1
- **No error handling**: -0.1

---

## Action Types Reference

| Action Type | Purpose | Example |
|-------------|---------|---------|
| `NavigateAction` | Navigate to URL | `{"type": "NavigateAction", "url": "http://example.com"}` |
| `ClickAction` | Click element | `{"type": "ClickAction", "selector": {...}}` |
| `TypeAction` | Input text | `{"type": "TypeAction", "selector": {...}, "text": "value"}` |
| `WaitAction` | Wait for condition | `{"type": "WaitAction", "condition": "page_loaded"}` |
| `ScrollAction` | Scroll page | `{"type": "ScrollAction", "direction": "down"}` |
| `SelectAction` | Select option | `{"type": "SelectAction", "selector": {...}, "value": "option"}` |
| `UploadAction` | Upload file | `{"type": "UploadAction", "selector": {...}, "file_path": "path"}` |
| `CustomAction` | Custom JS | `{"type": "CustomAction", "script": "console.log('test')"}` |

## Selector Types Reference

| Selector Type | Purpose | Example |
|---------------|---------|---------|
| `attributeValueSelector` | Select by attribute | `{"type": "attributeValueSelector", "attribute": "id", "value": "login-btn"}` |
| `tagContainsSelector` | Select by text content | `{"type": "tagContainsSelector", "value": "Login"}` |
| `xpathSelector` | Select by XPath | `{"type": "xpathSelector", "value": "//button[@class='login']"}` |

---

## Key Success Factors

1. **Accurate Element Identification**: Use the most reliable selectors
2. **Complete Task Coverage**: Address every requirement in the prompt
3. **Logical Action Flow**: Actions should follow a natural sequence
4. **Error Prevention**: Include appropriate waits and checks
5. **Efficiency**: Minimize unnecessary actions
6. **Robustness**: Handle dynamic content and loading states
