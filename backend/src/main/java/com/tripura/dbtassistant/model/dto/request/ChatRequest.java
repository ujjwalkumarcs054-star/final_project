package com.tripura.dbtassistant.model.dto.request;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
public class ChatRequest {
    @NotBlank(message = "Question cannot be empty")
    private String question;

    // Scheme discussed in the previous turn, sent back by the
    // frontend so vague follow-ups ("what documents are needed for
    // it") can be resolved by the RAG service instead of triggering
    // an unscoped fresh search. Optional — null on a fresh question.
    private String previousScheme;
}