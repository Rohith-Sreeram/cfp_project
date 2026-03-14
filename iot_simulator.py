import cv2
import base64
import asyncio
import websockets
import json
import time
import os
import math

async def run_simulator():
    uri = "ws://localhost:8000/ws/iot"

    # Simulated RFID Database (Mapping to registered students)
    DECLARED_RFIDS = ["RFID_99230040389", "RFID_9923005130", "RFID_1", "RFID_2", "RFID_3"]

    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to server!")
            is_faculty_verified = False
            faculty_name = "Unknown"
            faculty_rfid = None
            
            print("\n" + "="*40)
            print("INITIALIZING CAMERA... Press SPACE in the video window to scan Faculty RFID.")
            print("="*40 + "\n")

            # --- STEP 2: Start Camera & Main Loop ---
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                print("Error: Could not open webcam.")
                return

            is_scanning = False
            feedback_msg = "SCAN READY"
            feedback_color = (16, 185, 129)
            feedback_timer = 0

            import random  # For random RFID selection

            async def receive_responses():
                """Background task to print server responses."""
                nonlocal feedback_msg, feedback_color, feedback_timer, \
                         is_faculty_verified, faculty_name, faculty_rfid
                try:
                    async for message in websocket:
                        try:
                            resp = json.loads(message)
                            msg_type = resp.get("type", "")
                            
                            if msg_type == "faculty_status":
                                if resp.get("verified"):
                                    print(f"[SERVER] ✅ Faculty Verified: {resp.get('faculty_name')}")
                                    is_faculty_verified = True
                                    faculty_name = resp.get("faculty_name")
                                    # Store verified RFID for attendance session
                                    faculty_rfid = resp.get("faculty_rfid")
                                    feedback_msg = "FACULTY VERIFIED"
                                    feedback_color = (16, 185, 129)
                                else:
                                    msg = resp.get('message', 'INVALID FACULTY CARD')
                                    print(f"[SERVER] ❌ Faculty verification failed: {msg}")
                                    feedback_msg = msg.upper()[:30] # Fits in UI box
                                    feedback_color = (0, 0, 200)
                                    is_faculty_verified = False
                                    faculty_name = "Unknown"
                                    faculty_rfid = None
                                feedback_timer = time.time() + 4.0

                            elif msg_type == "detection":
                                student_name = resp.get("student_name", "Unknown")
                                match_status = resp.get("status", "")
                                print(f"[SERVER] ✅ Detected: {student_name} | Status: {match_status}")
                                feedback_msg = f"MATCH: {student_name}"
                                feedback_color = (16, 185, 129)  # Green
                                feedback_timer = time.time() + 2.5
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
                header_text = f"HYBRID BIOMETRIC NODE"
                if is_faculty_verified:
                    header_text += f" | ACTIVE: {faculty_name}"
                else:
                    header_text += " | LOCKED (Scan Faculty RFID)"
                
                cv2.putText(frame, header_text, (20, 45),
                            cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 2)

                # Dynamic Scanner Box
                box_size = 280
                tl = (w//2 - box_size//2, h//2 - box_size//2)
                br = (w//2 + box_size//2, h//2 + box_size//2)

                if not is_faculty_verified:
                    color = (0, 165, 255) # Orange/Lock color
                else:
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
                
                if not is_faculty_verified:
                    display_msg = "ATTENDANCE LOCKED" if time.time() > feedback_timer else feedback_msg
                    controls_text = "[SPACE] SCAN FACULTY RFID"
                else:
                    display_msg = "SCAN READY" if time.time() > feedback_timer else feedback_msg
                    controls_text = "[S/Space] BOTH | [F] FACE | [R] RFID"

                cv2.putText(frame, f"STATUS: {display_msg}", (30, h-45),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, current_color, 2)
                cv2.putText(frame, controls_text, (w - 420, h-45),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255) if not is_faculty_verified else (180, 180, 180), 1)

                # Show frame
                cv2.imshow("Multi-Modal Attendance Simulator", frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break

                payload = {} # No longer need faculty_email in payload by default
                trigger_send = False

                # Student Scanning Logic
                if faculty_rfid:
                    payload["faculty_rfid"] = faculty_rfid

                if key in [ord('s'), ord(' ')] and not is_scanning:
                    if not is_faculty_verified:
                        print("\n--- INITIATING FACULTY SCAN ---")
                        fac_rfid_in = input("Please sweep Faculty RFID: ").strip()
                        if fac_rfid_in:
                            is_scanning = True
                            feedback_msg = "VERIFYING FACULTY..."
                            feedback_color = (168, 85, 247)
                            feedback_timer = time.time() + 1.0
                            payload["type"] = "faculty_verify"
                            payload["rfid_id"] = fac_rfid_in
                            trigger_send = True
                        else:
                            print("Scan cancelled.")
                    else:
                        # BOTH Face + RFID
                        print("\n--- INITIATING FULL SCAN ---")
                        student_rfid = input("Please scan student RFID (enter card number): ").strip()
                        if student_rfid:
                            is_scanning = True
                            feedback_msg = "VERIFYING STUDENT..."
                            feedback_color = (168, 85, 247)
                            feedback_timer = time.time() + 1.0
                            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                            payload["face_image_base64"] = base64.b64encode(buffer).decode('utf-8')
                            payload["rfid_id"] = student_rfid
                            trigger_send = True
                        else:
                            print("Scan cancelled.")

                elif key == ord('f') and not is_scanning:
                    # FACE ONLY
                    is_scanning = True
                    feedback_msg = "CAPTURING FACE..."
                    feedback_color = (99, 102, 241)
                    feedback_timer = time.time() + 1.0
                    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    payload["face_image_base64"] = base64.b64encode(buffer).decode('utf-8')
                    trigger_send = True

                elif key == ord('r') and not is_scanning:
                    # RFID ONLY
                    print("\n--- INITIATING RFID SCAN ---")
                    student_rfid = input("Please scan student RFID (enter card number): ").strip()
                    if student_rfid:
                        is_scanning = True
                        feedback_msg = "READING RFID..."
                        feedback_color = (168, 85, 247)
                        feedback_timer = time.time() + 1.0
                        payload["rfid_id"] = student_rfid
                        trigger_send = True
                    else:
                        print("Scan cancelled.")

                if trigger_send:
                    try:
                        await websocket.send(json.dumps(payload))
                        print(f"[SENT] Payload keys: {list(payload.keys())}")
                        if is_faculty_verified:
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
