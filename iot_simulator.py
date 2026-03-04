import cv2
import base64
import asyncio
import websockets
import json
import time
import os
import math

async def run_simulator(section_id=None):
    uri = "ws://localhost:8000/ws/iot"

    if section_id is None:
        try:
            section_id = int(input("Enter Section ID to simulate attendance for (default: 1): ").strip() or "1")
        except ValueError:
            section_id = 1

    # Simulated RFID Database (Mapping to registered students)
    DECLARED_RFIDS = ["RFID_99230040389", "RFID_9923005130", "RFID_1", "RFID_2", "RFID_3"]

    # Initialize Camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print(f"\n--- MULTI-MODAL BIOMETRIC SIMULATOR (Section: {section_id}) ---")
    print(f"Connecting to: {uri}")
    print(f"Controls:")
    print(f" [S] or [SPACE] : SCAN BOTH (Face + RFID) -> Fully Verified")
    print(f" [F]           : SCAN FACE ONLY      -> Only Face Verified")
    print(f" [R]           : SCAN RFID ONLY      -> Only RFID Verified")
    print(f" [Q]           : QUIT\n")

    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to server!")

            is_scanning = False
            feedback_msg = "READY"
            feedback_color = (16, 185, 129)
            feedback_timer = 0

            import random  # For random RFID selection

            async def receive_responses():
                """Background task to print server responses."""
                nonlocal feedback_msg, feedback_color, feedback_timer
                try:
                    async for message in websocket:
                        try:
                            resp = json.loads(message)
                            msg_type = resp.get("type", "")
                            student_name = resp.get("student_name", "Unknown")
                            match_status = resp.get("status", "")
                            if msg_type == "detection":
                                print(f"[SERVER] ✅ Detected: {student_name} | Status: {match_status}")
                                feedback_msg = f"MATCH: {student_name}"
                                feedback_color = (16, 185, 129)  # Green
                            elif msg_type == "no_match":
                                print(f"[SERVER] ❌ No Match Found")
                                feedback_msg = "NO MATCH FOUND"
                                feedback_color = (0, 0, 200)  # Red
                            feedback_timer = time.time() + 2.5
                        except Exception as e:
                            print(f"[RECV ERROR] {e}")
                except Exception:
                    pass

            # Start background response receiver
            recv_task = asyncio.create_task(receive_responses())

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Processing for display
                frame = cv2.flip(frame, 1)
                h, w, _ = frame.shape

                # --- MODERN AI UI OVERLAY ---
                # Header Bar
                cv2.rectangle(frame, (0, 0), (w, 70), (45, 45, 45), -1)
                cv2.putText(frame, f"HYBRID BIOMETRIC NODE  [Section: {section_id}]", (20, 45),
                            cv2.FONT_HERSHEY_DUPLEX, 0.75, (255, 255, 255), 2)

                # Dynamic Scanner Box
                box_size = 280
                tl = (w//2 - box_size//2, h//2 - box_size//2)
                br = (w//2 + box_size//2, h//2 + box_size//2)

                color = (99, 102, 241) if not is_scanning else (168, 85, 247)
                cv2.rectangle(frame, tl, br, color, 1)

                # Corner accents
                length = 35
                cv2.line(frame, tl, (tl[0]+length, tl[1]), color, 4)
                cv2.line(frame, tl, (tl[0], tl[1]+length), color, 4)
                cv2.line(frame, (br[0]-length, br[1]), br, color, 4)
                cv2.line(frame, (br[0], br[1]-length), br, color, 4)

                # Scanning Animation Line
                if is_scanning:
                    scan_line_y = int(tl[1] + (box_size * (0.5 + 0.5 * math.sin(time.time() * 10))))
                    cv2.line(frame, (tl[0], scan_line_y), (br[0], scan_line_y), (168, 85, 247), 2)

                # Info Panel
                cv2.rectangle(frame, (0, h-80), (w, h), (20, 20, 20), -1)
                current_color = feedback_color if time.time() <= feedback_timer else (180, 180, 180)
                display_msg = "SCAN READY" if time.time() > feedback_timer else feedback_msg

                cv2.putText(frame, f"STATUS: {display_msg}", (30, h-45),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, current_color, 2)
                cv2.putText(frame, "[S/Space] BOTH | [F] FACE | [R] RFID", (w - 380, h-45),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)

                # Show frame
                cv2.imshow("Multi-Modal Attendance Simulator", frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break

                payload = {"section_id": section_id}
                trigger_send = False

                # --- KEY: Build payload before setting is_scanning ---
                if key in [ord('s'), ord(' ')] and not is_scanning:
                    # BOTH Face + RFID
                    is_scanning = True
                    feedback_msg = "SCANNING FACE + RFID..."
                    feedback_color = (168, 85, 247)
                    feedback_timer = time.time() + 0.5
                    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    payload["face_image_base64"] = base64.b64encode(buffer).decode('utf-8')
                    payload["rfid_id"] = random.choice(DECLARED_RFIDS)
                    trigger_send = True

                elif key == ord('f') and not is_scanning:
                    # FACE ONLY
                    is_scanning = True
                    feedback_msg = "CAPTURING FACE..."
                    feedback_color = (99, 102, 241)
                    feedback_timer = time.time() + 0.5
                    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    payload["face_image_base64"] = base64.b64encode(buffer).decode('utf-8')
                    trigger_send = True

                elif key == ord('r') and not is_scanning:
                    # RFID ONLY
                    is_scanning = True
                    feedback_msg = "READING RFID..."
                    feedback_color = (168, 85, 247)
                    feedback_timer = time.time() + 0.5
                    payload["rfid_id"] = random.choice(DECLARED_RFIDS)
                    trigger_send = True

                if trigger_send:
                    try:
                        await websocket.send(json.dumps(payload))
                        print(f"[SENT] Payload keys: {list(payload.keys())}")
                        feedback_msg = "SENT — Awaiting server response..."
                        feedback_color = (245, 158, 11)
                        feedback_timer = time.time() + 2.0
                    except Exception as e:
                        print(f"Transmission error: {e}")
                        feedback_msg = "ERROR: LINK FAILED"
                        feedback_color = (0, 0, 255)
                        feedback_timer = time.time() + 2.0

                    await asyncio.sleep(0.3)  # Small cooldown between scans
                    is_scanning = False

                await asyncio.sleep(0.01)

            recv_task.cancel()

    except Exception as e:
        print(f"Server link failure: {e}")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("Simulator Disconnected.")

if __name__ == "__main__":
    asyncio.run(run_simulator())
