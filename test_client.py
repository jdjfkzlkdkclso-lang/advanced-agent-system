#!/data/data/com.termux/files/usr/bin/python3
import asyncio
import json
import websockets

async def test_agent():
    uri = "ws://localhost:8765"
    
    test_cases = [
        {"action": "ping", "payload": {}},
        {"action": "system_status", "payload": {}},
        {"action": "analyze", "payload": {"text": "Hola mundo desde Termux"}},
    ]
    
    try:
        async with websockets.connect(uri) as websocket:
            for test in test_cases:
                print(f"\n[TEST] Enviando: {test['action']}")
                await websocket.send(json.dumps(test))
                response = await websocket.recv()
                print(f"[RESPUESTA] {json.dumps(json.loads(response), indent=2)}")
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    asyncio.run(test_agent())
