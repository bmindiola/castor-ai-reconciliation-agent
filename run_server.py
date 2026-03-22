"""Server runner script for PyCharm compatibility."""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("reconciliation_agent.main:app", reload=True, port=8000)
