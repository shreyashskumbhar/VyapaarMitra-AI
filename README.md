# VyapaarMitra-AI
### Smart Business Management System for Small and Street Vendors

VyapaarMitra-AI is a web-based business management application designed to help small business owners and street vendors manage their daily business operations efficiently.

The application provides a centralized platform to manage products, record sales, track expenses, monitor inventory, and analyze business performance through a simple and user-friendly interface.

Developed as part of an internship project, VyapaarMitra-AI combines Python-based web development with exposure to IBM AI technologies.

---

## Key Features

### 1. Business Dashboard
- View overall business performance.
- Monitor total revenue and gross profit.
- Track expenses and net profit.
- View daily business performance.

### 2. Product Management
- Add new products.
- View available product details.
- Update product prices and information.
- Maintain product inventory records.

### 3. Sales Management
- Record product sales.
- Maintain sales transaction history.
- Calculate total revenue and gross profit.
- Automatically update inventory after successful sales.

### 4. Expense Management
- Record daily business expenses.
- View expense history.
- Track total business expenses.

### 5. Inventory Management
- Monitor available stock.
- Identify low-stock products.
- Identify out-of-stock products.
- View inventory valuation.

### 6. Business Analytics
- Analyze revenue and gross profit.
- Monitor total expenses.
- Calculate net profit.
- View transaction counts and units sold.

### 7. Native Business Assistant
- Interact with business data using structured commands.
- View products, sales, expenses, inventory, and analytics.
- Stage business operations for confirmation before execution.
- Confirm or cancel pending operations.

**Note:** The current native assistant is a command-based assistant, not an LLM-powered chatbot.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | SQLite |
| API Communication | REST API |
| HTTP Requests | Requests |
| Data Validation | Pydantic |
| Authentication | API Key and JWT |
| Security | Cryptography |
| Development Assistant | IBM Bob |
| AI Agent Platform | IBM watsonx Orchestrate |

---

## IBM Technologies Used

### IBM Bob
IBM Bob was used as an AI-powered development assistant to support:
- Code generation and implementation.
- Debugging and troubleshooting.
- Code review and improvements.
- Development workflow assistance.

### IBM watsonx Orchestrate
IBM watsonx Orchestrate was explored for:
- Creating and configuring AI agents.
- Exploring enterprise AI agent capabilities.
- Testing agent functionality in the IBM environment.
- Evaluating integration with the business management application.

The watsonx Orchestrate agent was configured and tested in the IBM environment. Its embedded integration into the final Streamlit application remained unresolved. Therefore, the working application currently uses the native command-based business assistant.

---

## Project Architecture

The application follows a frontend-backend architecture.

**Frontend:**
Streamlit provides the user interface and business management pages.

**Backend:**
FastAPI handles business operations, API requests, validation, and application logic.

**Database:**
SQLite stores product, sales, and expense information.

**Communication:**
The frontend communicates with the backend through REST API endpoints.

### Application Flow

```text
        User
          |
          v
   Streamlit Frontend
          |
          v
     API Client
          |
          v
     FastAPI Backend
          |
          v
      SQLite Database
          |
          v
 Business Data and Analytics
```

---

## Project Structure

```text
VyapaarMitra-AI/
│
├── frontend/
│   ├── app.py
│   ├── api_client.py
│   ├── config.py
│   │
│   └── pages/
│       ├── 1_Dashboard.py
│       ├── 2_Products.py
│       ├── 3_Sales.py
│       ├── 4_Expenses.py
│       ├── 5_Inventory.py
│       └── 6_AI_Assistant.py
│
├── auth.py
├── database.py
├── main.py
├── openapi.json
├── requirements.txt
├── .gitignore
├── README.md
└── vyapaarmitra.db
```

---

## Installation and Setup

### Prerequisites

- Python 3.12
- pip
- Windows, Linux, or macOS

### Step 1: Clone the Repository

```bash
git clone https://github.com/shreyashskumbhar/VyapaarMitra-AI
cd VyapaarMitra-AI
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Set the API key required by the application.

For Windows PowerShell:

```powershell
$env:VYAPAARMITRA_API_KEY = "YOUR_API_KEY"
```

Use the appropriate API key configured for your application. Never publish actual credentials in a public repository.

### Step 6: Start the Backend

Open a terminal in the project directory:

```bash
python -m uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### Step 7: Start the Frontend

Open a second terminal, activate the virtual environment, and execute:

```bash
python -m streamlit run frontend/app.py
```

The application will open in your browser, usually at:

http://localhost:8501

---

## Business Analytics

The application provides the following business metrics:

- Total Revenue
- Gross Profit
- Total Expenses
- Net Profit
- Total Transactions
- Units Sold
- Inventory Units

**Net Profit Calculation:**

Net Profit = Gross Profit - Total Expenses

---

## Security Features

- API-key authentication for protected API endpoints.
- JWT functionality in the authentication implementation.
- Input validation using Pydantic.
- Environment variables for sensitive configuration.
- Sensitive files excluded through `.gitignore`.

---

## Testing and Validation

The following application workflows were manually tested:

- Dashboard data display.
- Product creation and updates.
- Sales recording and inventory deduction.
- Expense recording.
- Inventory monitoring.
- Business analytics.
- Assistant command execution.
- Confirmation and cancellation of write operations.

Python syntax validation and package dependency checks were also completed.

---

## Future Enhancements

- Advanced AI-powered business recommendations.
- Successful integration of IBM watsonx Orchestrate into the application.
- Sales forecasting and demand prediction.
- Automated business report generation.
- Multi-user support and role-based access control.
- Improved mobile-friendly interface.

---

## Conclusion

VyapaarMitra-AI aims to simplify everyday business management for small vendors by providing essential tools for product management, sales tracking, expense monitoring, inventory management, and business analytics.

The project also provided practical exposure to Python web development, REST API development, database management, AI-assisted software development using IBM Bob, and AI agent exploration using IBM watsonx Orchestrate.

---

## Acknowledgement

We sincerely acknowledge the support and guidance provided by our internship mentors and the opportunity to explore IBM technologies during the development of this project.

**Project:** VyapaarMitra-AI  
**Category:** Business Management System  
**Development:** Python, FastAPI, Streamlit, SQLite and IBM Technologies