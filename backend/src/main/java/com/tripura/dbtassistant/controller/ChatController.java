package com.tripura.dbtassistant.controller;

import com.tripura.dbtassistant.model.dto.request.ChatRequest;
import com.tripura.dbtassistant.model.dto.response.ChatResponse;
import com.tripura.dbtassistant.service.ChatService;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestController
@RequestMapping("/api/chat")
public class ChatController {

    @Autowired private ChatService chatService;

    // POST /api/chat/ask
    @PostMapping("/ask")
    public ResponseEntity<ChatResponse> askQuestion(
            @Valid @RequestBody ChatRequest request,
            @AuthenticationPrincipal UserDetails userDetails) {
        // Use authenticated user email or default to "anonymous"
        String userEmail = userDetails != null ? userDetails.getUsername() : "anonymous";
        return ResponseEntity.ok(
                chatService.askQuestion(request, userEmail));
    }

    // GET /api/chat/history
    @GetMapping("/history")
    public ResponseEntity<List<ChatResponse>> getChatHistory(
            @AuthenticationPrincipal UserDetails userDetails) {
        // Use authenticated user email or default to "anonymous"
        String userEmail = userDetails != null ? userDetails.getUsername() : "anonymous";
        return ResponseEntity.ok(chatService.getChatHistory(userEmail));
    }
}