import uvicorn

if __name__ == "__main__":
    uvicorn.run("avas_ai.main:app", host="0.0.0.0", port=8090)
