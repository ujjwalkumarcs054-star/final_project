package com.tripura.dbtassistant.model.dto.response;

import lombok.*;

@Data @Builder @NoArgsConstructor @AllArgsConstructor
public class ChatResponse {
    private String question;
    private String answer;
    private String timestamp;
}