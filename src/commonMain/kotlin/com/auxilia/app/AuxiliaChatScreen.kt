package com.auxilia.app

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch
import org.jetbrains.compose.resources.painterResource
// Assuming generated resource imports for KMP
import auxilia.composeapp.generated.resources.Res
import auxilia.composeapp.generated.resources.image_143dff

@Composable
fun AuxiliaChatScreen(apiClient: LmStudioClient) {
    val coroutineScope = rememberCoroutineScope()
    var inputText by remember { mutableStateOf("") }
    var isTyping by remember { mutableStateOf(false) }
    
    // Initialize with system prompt for CBT context
    var chatHistory by remember { 
        mutableStateOf(listOf(
            ChatMessage(role = "system", content = "You are Auxilia, a supportive CBT therapy companion. Help the user reframe negative thoughts.")
        )) 
    }

    Column(modifier = Modifier.fillMaxSize().background(Color(0xFFF5F7FA))) {
        // Header
        Surface(shadowElevation = 4.dp, color = Color.White) {
            Row(
                modifier = Modifier.fillMaxWidth().padding(16.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Image(
                    painter = painterResource(Res.drawable.image_143dff), 
                    contentDescription = "Auxilia Logo",
                    modifier = Modifier.size(48.dp)
                )
                Spacer(modifier = Modifier.width(12.dp))
                Text("Auxilia CBT Companion", style = MaterialTheme.typography.titleLarge)
            }
        }

        // Chat Messages
        LazyColumn(
            modifier = Modifier.weight(1f).padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(chatHistory.filter { it.role != "system" }) { message ->
                ChatBubble(message)
            }
            if (isTyping) {
                item { Text("Auxilia is typing...", color = Color.Gray, modifier = Modifier.padding(8.dp)) }
            }
        }

        // Input Area
        Row(
            modifier = Modifier.fillMaxWidth().padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            OutlinedTextField(
                value = inputText,
                onValueChange = { inputText = it },
                modifier = Modifier.weight(1f),
                placeholder = { Text("How are you feeling today?") }
            )
            Spacer(modifier = Modifier.width(8.dp))
            Button(
                onClick = {
                    if (inputText.isNotBlank()) {
                        val userMessage = ChatMessage(role = "user", content = inputText)
                        chatHistory = chatHistory + userMessage
                        inputText = ""
                        isTyping = true
                        
                        coroutineScope.launch {
                            val replyText = apiClient.sendMessage(chatHistory)
                            if (replyText != null) {
                                chatHistory = chatHistory + ChatMessage(role = "assistant", content = replyText)
                            }
                            isTyping = false
                        }
                    }
                },
                enabled = !isTyping && inputText.isNotBlank()
            ) {
                Text("Send")
            }
        }
    }
}

@Composable
fun ChatBubble(message: ChatMessage) {
    val isUser = message.role == "user"
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = if (isUser) Arrangement.End else Arrangement.Start
    ) {
        Surface(
            color = if (isUser) Color(0xFF00796B) else Color.White,
            shape = MaterialTheme.shapes.medium,
            shadowElevation = 1.dp,
            modifier = Modifier.widthIn(max = 280.dp)
        ) {
            Text(
                text = message.content,
                color = if (isUser) Color.White else Color.Black,
                modifier = Modifier.padding(12.dp)
            )
        }
    }
}
