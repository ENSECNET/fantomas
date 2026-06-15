"""
Fantomas — on-prem launcher.

Starts the FastAPI app on http://localhost:7777 (loopback only) and opens it
in the default browser. Nothing is exposed to the network.

NOTE: skeleton entry point.
"""

def main():
    print("Fantomas — FTD rule-set migration tool")
    print("on-prem, loopback only: http://localhost:7777")
    # uvicorn.run("fantomas.api.app:app", host="127.0.0.1", port=7777)

if __name__ == "__main__":
    main()
