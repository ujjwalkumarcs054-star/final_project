package com.tripura.dbtassistant.model.entity;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "dbt_applications")
@Getter @Setter @NoArgsConstructor @AllArgsConstructor @Builder
public class DbtApplication {

    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "application_id", nullable = false, unique = true)
    private String applicationId;

    @Column(name = "beneficiary_name", nullable = false)
    private String beneficiaryName;

    @Column(name = "scheme_name", nullable = false)
    private String schemeName;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private ApplicationStatus status;

    private Double amount;

    @Column(name = "bank_account")
    private String bankAccount;

    @Column(name = "ifsc_code")
    private String ifscCode;

    @Column(name = "failure_reason")
    private String failureReason;

    @Column(name = "payment_date")
    private LocalDateTime paymentDate;

    @Column(name = "created_at", updatable = false)
    private LocalDateTime createdAt;

    @Column(name = "updated_at")
    private LocalDateTime updatedAt;

    @PrePersist  protected void onCreate() { createdAt = updatedAt = LocalDateTime.now(); }
    @PreUpdate   protected void onUpdate() { updatedAt = LocalDateTime.now(); }

    public enum ApplicationStatus {
        PENDING, APPROVED, PAYMENT_PROCESSED, PAYMENT_FAILED, REJECTED
    }
}