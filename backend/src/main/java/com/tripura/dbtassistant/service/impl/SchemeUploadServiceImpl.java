package com.tripura.dbtassistant.service.impl;

import com.tripura.dbtassistant.exception.BadRequestException;
import com.tripura.dbtassistant.exception.ServiceException;
import com.tripura.dbtassistant.service.SchemeUploadService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.reactive.function.BodyInserters;
import org.springframework.web.reactive.function.client.WebClient;
import java.util.Map;

@Service
public class SchemeUploadServiceImpl implements SchemeUploadService {

    @Autowired private WebClient.Builder webClientBuilder;
    @Value("${rag.service.url}") private String ragServiceUrl;

    @Override
    public String uploadScheme(MultipartFile file, String schemeName) {
        if (file.isEmpty()) throw new BadRequestException("File is empty");
        if (!"application/pdf".equals(file.getContentType()))
            throw new BadRequestException("Only PDF files are allowed");

        try {
            MultipartBodyBuilder builder = new MultipartBodyBuilder();
            builder.part("file", new ByteArrayResource(file.getBytes()) {
                @Override public String getFilename() { return file.getOriginalFilename(); }
            }).contentType(MediaType.APPLICATION_PDF);
            builder.part("scheme_name", schemeName);

            Map<?,?> response = webClientBuilder.build()
                    .post().uri(ragServiceUrl + "/upload")
                    .contentType(MediaType.MULTIPART_FORM_DATA)
                    .body(BodyInserters.fromMultipartData(builder.build()))
                    .retrieve().bodyToMono(Map.class).block();

            String msg = response != null ? (String) response.get("message") : "Processed";
            return "Scheme '" + schemeName + "' uploaded and indexed. " + msg;
        } catch (Exception e) {
            throw new ServiceException("Failed to process PDF: " + e.getMessage());
        }
    }
}