package com.tripura.dbtassistant.controller;

import com.tripura.dbtassistant.service.SchemeUploadService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import java.util.Map;

@RestController
@RequestMapping("/api/admin")
@PreAuthorize("hasRole('ADMIN')")
public class AdminController {

    @Autowired private SchemeUploadService schemeUploadService;

    // POST /api/admin/upload  (ADMIN only)
    @PostMapping("/upload")
    public ResponseEntity<Map<String, String>> uploadScheme(
            @RequestParam("file") MultipartFile file,
            @RequestParam("schemeName") String schemeName) {
        String message = schemeUploadService.uploadScheme(file, schemeName);
        return ResponseEntity.ok(Map.of("message", message));
    }
}