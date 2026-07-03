package com.tripura.dbtassistant.service;

import com.tripura.dbtassistant.model.dto.response.DbtStatusResponse;

public interface DbtService {

    DbtStatusResponse getStatus(String applicationId);
}