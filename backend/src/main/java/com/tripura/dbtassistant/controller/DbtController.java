package com.tripura.dbtassistant.controller;

import com.tripura.dbtassistant.model.dto.response.DbtStatusResponse;
import com.tripura.dbtassistant.service.DbtService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/dbt")
public class DbtController {

    @Autowired private DbtService dbtService;

    // GET /api/dbt/status?applicationId=TRP-2024-000001
    @GetMapping("/status")
    public ResponseEntity<DbtStatusResponse> getStatus(@RequestParam String applicationId) {
        return ResponseEntity.ok(dbtService.getStatus(applicationId));
    }
}