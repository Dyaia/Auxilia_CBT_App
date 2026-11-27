package com.auxilia.app

import io.ktor.client.*
import io.ktor.client.call.*
import io.ktor.client.engine.cio.*
import io.ktor.client.plugins.contentnegotiation.*
import io.ktor.client.request.*
import io.ktor.client.statement.*
import io.ktor.http.*
import io.ktor.serialization.kotlinx.json.*
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class ChatRequest(
    val model: String = "cbt_bot",
    val messages: List<ChatMessage>,
    val temperature: Double = 0.7
)

@Serializable
data class ChatMessage(
    val role: String,
    val content: String
)

@Serializable
data class ChatResponse(
    val choices: List<Choice>
)

@Serializable
data class Choice(
    val message: ChatMessage
)

class LmStudioClient(
    // Use "http://127.0.0.1:1234/v1/chat/completions" when running locally on Windows/Desktop
    // Use "http://10.0.2.2:1234/v1/chat/completions" when running in an Android Emulator
    // Use "http://<YOUR_LAN_IP>:1234/v1/chat/completions" for a physical Android/iOS device
    private val serverUrl: String = "http://127.0.0.1:1234/v1/chat/completions",
    private val modelName: String = "cbt_bot"
) {
    private val client = HttpClient(CIO) {
        install(ContentNegotiation) {
            json(Json { ignoreUnknownKeys = true })
        }
    }

    suspend fun sendMessage(history: List<ChatMessage>): String? {
        return try {
            val requestBody = ChatRequest(model = modelName, messages = history)
            val response: ChatResponse = client.post(serverUrl) {
                contentType(ContentType.Application.Json)
                setBody(requestBody)
            }.body()
            
            response.choices.firstOrNull()?.message?.content
        } catch (e: Exception) {
            e.printStackTrace()
            "Error connecting to LM Studio: ${e.message}"
        }
    }
}
