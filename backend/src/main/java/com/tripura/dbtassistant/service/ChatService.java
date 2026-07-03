package com.tripura.dbtassistant.service;

import com.tripura.dbtassistant.model.dto.request.ChatRequest;
import com.tripura.dbtassistant.model.dto.response.ChatResponse;

import java.util.List;

public interface ChatService {

    ChatResponse askQuestion(ChatRequest request, String userEmail);

    List<ChatResponse> getChatHistory(String userEmail);
}