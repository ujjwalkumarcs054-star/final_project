package com.tripura.dbtassistant.service.impl;

import com.tripura.dbtassistant.exception.ResourceNotFoundException;
import com.tripura.dbtassistant.exception.ServiceException;
import com.tripura.dbtassistant.model.dto.request.ChatRequest;
import com.tripura.dbtassistant.model.dto.response.ChatResponse;
import com.tripura.dbtassistant.model.entity.ChatHistory;
import com.tripura.dbtassistant.model.entity.User;
import com.tripura.dbtassistant.repository.ChatHistoryRepository;
import com.tripura.dbtassistant.repository.UserRepository;
import com.tripura.dbtassistant.service.ChatService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
public class ChatServiceImpl implements ChatService {

    @Autowired private ChatHistoryRepository chatHistoryRepository;
    @Autowired private UserRepository userRepository;
    @Autowired private WebClient.Builder webClientBuilder;
    @Value("${rag.service.url}") private String ragServiceUrl;

    @Override
    public ChatResponse askQuestion(ChatRequest request, String userEmail) {
        // Get or create user if it doesn't exist
        User user = userRepository.findByEmail(userEmail)
                .orElseGet(() -> createDefaultUser(userEmail));

        String answer;
        String contextScheme = null;
        try {
            // Build the body dynamically so previous_scheme is only
            // included when actually present, matching what the
            // Python RAG service expects.
            Map<String, Object> ragRequestBody = new HashMap<>();
            ragRequestBody.put("question", request.getQuestion());
            if (request.getPreviousScheme() != null) {
                ragRequestBody.put("previous_scheme", request.getPreviousScheme());
            }

            Map<?,?> ragResponse = webClientBuilder.build()
                    .post().uri(ragServiceUrl + "/chat")
                    .bodyValue(ragRequestBody)
                    .retrieve().bodyToMono(Map.class).block();

            answer = ragResponse != null
                    ? (String) ragResponse.get("answer")
                    : "Sorry, I could not get an answer right now.";

            contextScheme = ragResponse != null
                    ? (String) ragResponse.get("context_scheme")
                    : null;
        } catch (Exception e) {
            throw new ServiceException("Could not reach AI service. Please try again later.");
        }

        chatHistoryRepository.save(ChatHistory.builder()
                .user(user).question(request.getQuestion()).answer(answer).build());

        return ChatResponse.builder()
                .question(request.getQuestion()).answer(answer)
                .timestamp(LocalDateTime.now().format(
                        DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")))
                .contextScheme(contextScheme)
                .build();
    }

    @Override
    public List<ChatResponse> getChatHistory(String userEmail) {
        User user = userRepository.findByEmail(userEmail)
                .orElseThrow(() -> new ResourceNotFoundException("User not found: " + userEmail));
        return chatHistoryRepository.findByUserIdOrderByCreatedAtDesc(user.getId())
                .stream().map(h -> ChatResponse.builder()
                        .question(h.getQuestion()).answer(h.getAnswer())
                        .timestamp(h.getCreatedAt().format(
                                DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")))
                        .build()).collect(Collectors.toList());
    }

    private User createDefaultUser(String userEmail) {
        User newUser = User.builder()
                .email(userEmail)
                .name(userEmail.equals("anonymous") ? "Guest User" : userEmail)
                .password("N/A")
                .role(User.Role.USER)
                .build();
        return userRepository.save(newUser);
    }
}