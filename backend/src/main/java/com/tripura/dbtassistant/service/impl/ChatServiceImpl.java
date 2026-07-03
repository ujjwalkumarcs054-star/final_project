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
        try {
            Map<?,?> ragResponse = webClientBuilder.build()
                    .post().uri(ragServiceUrl + "/chat")
                    .bodyValue(Map.of("question", request.getQuestion()))
                    .retrieve().bodyToMono(Map.class).block();
            answer = ragResponse != null
                    ? (String) ragResponse.get("answer")
                    : "Sorry, I could not get an answer right now.";
        } catch (Exception e) {
            throw new ServiceException("Could not reach AI service. Please try again later.");
        }

        chatHistoryRepository.save(ChatHistory.builder()
                .user(user).question(request.getQuestion()).answer(answer).build());

        return ChatResponse.builder()
                .question(request.getQuestion()).answer(answer)
                .timestamp(LocalDateTime.now().format(
                        DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")))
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

    /**
     * Creates a default user for anonymous access
     */
    private User createDefaultUser(String userEmail) {
        User newUser = User.builder()
                .email(userEmail)
                .name(userEmail.equals("anonymous") ? "Guest User" : userEmail)
                .password("N/A") // Not used for anonymous access
                .role(User.Role.USER)
                .build();
        return userRepository.save(newUser);
    }
}