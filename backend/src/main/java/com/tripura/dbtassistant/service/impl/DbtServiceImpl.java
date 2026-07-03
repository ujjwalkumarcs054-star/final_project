package com.tripura.dbtassistant.service.impl;

import com.tripura.dbtassistant.exception.ResourceNotFoundException;
import com.tripura.dbtassistant.model.dto.response.DbtStatusResponse;
import com.tripura.dbtassistant.model.entity.DbtApplication;
import com.tripura.dbtassistant.repository.DbtApplicationRepository;
import com.tripura.dbtassistant.service.DbtService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import java.time.format.DateTimeFormatter;

@Service
public class DbtServiceImpl implements DbtService {

    @Autowired private DbtApplicationRepository dbtApplicationRepository;

    @Override
    public DbtStatusResponse getStatus(String applicationId) {
        DbtApplication app = dbtApplicationRepository
                .findByApplicationId(applicationId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No application found with ID: " + applicationId));

        String paymentDate = app.getPaymentDate() != null
                ? app.getPaymentDate().format(DateTimeFormatter.ofPattern("dd MMM yyyy, hh:mm a"))
                : null;

        return DbtStatusResponse.builder()
                .applicationId(app.getApplicationId())
                .beneficiaryName(app.getBeneficiaryName())
                .schemeName(app.getSchemeName())
                .status(app.getStatus().name())
                .amount(app.getAmount())
                .paymentDate(paymentDate)
                .failureReason(app.getFailureReason())
                .readableMessage(buildMessage(app))
                .build();
    }

    private String buildMessage(DbtApplication app) {
        return switch (app.getStatus()) {
            case PENDING ->
                    "Your application for " + app.getSchemeName() +
                            " is under review. Please check back later.";
            case APPROVED ->
                    "Your application for " + app.getSchemeName() +
                            " has been approved. Payment will be processed shortly.";
            case PAYMENT_PROCESSED ->
                    "Payment of Rs." + app.getAmount() + " for " + app.getSchemeName() +
                            " was successfully processed on " +
                            app.getPaymentDate().format(DateTimeFormatter.ofPattern("dd MMM yyyy")) + ".";
            case PAYMENT_FAILED ->
                    "Payment of Rs." + app.getAmount() + " for " + app.getSchemeName() +
                            " failed. Reason: " +
                            (app.getFailureReason() != null ? app.getFailureReason() : "Unknown") +
                            ". Please contact your local office.";
            case REJECTED ->
                    "Your application for " + app.getSchemeName() + " was rejected. Reason: " +
                            (app.getFailureReason() != null ? app.getFailureReason() : "Not specified") +
                            ". Please visit your local office for details.";
        };
    }
}