![Auxilia CBT App Banner](assets/banner.jpg)

# Auxilia CBT App Module

This folder contains the UI and networking components for your Auxilia CBT Companion, connected to LM Studio running your local Qwen model (`cbt_bot`).

## Files Included
- `run_local.py`: Ready-to-run local interface mirroring the Auxilia Compose UI that connects immediately to LM Studio.
- `src/commonMain/kotlin/com/auxilia/app/LmStudioClient.kt`: The Ktor API client configured to talk to LM Studio (`http://127.0.0.1:1234` locally or `http://10.0.2.2:1234` in Android Emulator).
- `src/commonMain/kotlin/com/auxilia/app/AuxiliaChatScreen.kt`: The Compose Multiplatform UI for the CBT chat interface.
- `build.gradle.kts`: Gradle dependencies snippet for Ktor and Kotlinx Serialization.
- `composeResources/drawable/image_143dff.jpg`: Logo placeholder.

---

## 1. Quick Start: Run Locally Now

Your fine-tuned model (`cbt_bot` / `Qwen2.5-7B-Instruct`) and LM Studio server are already configured.

To start the local app right away:
```powershell
python run_local.py
```
This will:
1. Verify LM Studio local server on port `1234` is running and the model is loaded.
2. Launch the Auxilia CBT interface in your default browser at `http://localhost:8000`.
3. Allow you to chat with Auxilia in real time.

---

## 2. LM Studio Server Commands

You can manage the local model server from your terminal anytime:

```powershell
# Start the local server
lms server start

# Load your fine-tuned CBT model
lms load cbt_bot

# Check status of loaded models
lms ps

# Stop the server when done
lms server stop
```

---

## 3. Using in a Compose Multiplatform (Android / Desktop) Project

If you are developing or compiling this as an Android / Compose app:
1. Copy `LmStudioClient.kt` and `AuxiliaChatScreen.kt` into your project's `commonMain/kotlin/com/auxilia/app/`.
2. Ensure the dependencies from `build.gradle.kts` are added to your project's `build.gradle.kts`.
3. Set the target IP in `LmStudioClient.kt`:
   - **Local PC / Desktop Compose**: `http://127.0.0.1:1234/v1/chat/completions` (default)
   - **Android Emulator**: `http://10.0.2.2:1234/v1/chat/completions`
   - **Physical Mobile Device**: `http://<YOUR_LAPTOP_IP>:1234/v1/chat/completions` (both device and laptop on same Wi-Fi)
