package com.tripura.dbtassistant.ai;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.Map;

@RestController
@RequestMapping("/api/ai")
@CrossOrigin("*")
public class AiController {

    private final WebClient webClient;

    public AiController() {
        this.webClient = WebClient.builder()
                .baseUrl("http://127.0.0.1:8000")
                .build();
    }

    @GetMapping("/ask")
    public ResponseEntity<?> askQuestion(
            @RequestParam String query
    ) {

        Object response = webClient.get()
                .uri(uriBuilder ->
                        uriBuilder
                                .path("/ask")
                                .queryParam("query", query)
                                .build()
                )
                .retrieve()
                .bodyToMono(Object.class)
                .block();

        return ResponseEntity.ok(response);
    }
}