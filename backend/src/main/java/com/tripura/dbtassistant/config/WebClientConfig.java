package com.tripura.dbtassistant.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.reactive.function.client.WebClient;

@Configuration
public class WebClientConfig {
    
    @Value("${rag.service.url:http://localhost:8000}")
    private String ragServiceUrl;
    
    @Bean
    public WebClient.Builder webClientBuilder() {
        return WebClient.builder();
    }
    
    @Bean(name = "ragWebClient")
    public WebClient ragWebClient(WebClient.Builder webClientBuilder) {
        return webClientBuilder.baseUrl(ragServiceUrl).build();
    }
}