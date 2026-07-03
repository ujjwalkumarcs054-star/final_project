package com.tripura.dbtassistant.service;

import org.springframework.web.multipart.MultipartFile;

public interface SchemeUploadService {

    String uploadScheme(MultipartFile file, String schemeName);
}