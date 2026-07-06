package com.tripura.dbtassistant.model.dto.response;

import lombok.*;

@Data @Builder @NoArgsConstructor @AllArgsConstructor
public class ChatResponse {
    private String question;
    private String answer;
    private String timestamp;

    // Scheme this answer was drawn from. The frontend should store
    // this and send it back as previousScheme on the next request.
    private String contextScheme;
}