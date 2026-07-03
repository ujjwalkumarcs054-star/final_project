package com.tripura.dbtassistant.model.dto.response;

import lombok.*;

@Data @Builder @NoArgsConstructor @AllArgsConstructor
public class DbtStatusResponse {
    private String applicationId;
    private String beneficiaryName;
    private String schemeName;
    private String status;
    private Double amount;
    private String paymentDate;
    private String failureReason;
    private String readableMessage;
}