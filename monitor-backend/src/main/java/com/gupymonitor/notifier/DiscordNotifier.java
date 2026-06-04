package com.gupymonitor.notifier;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.gupymonitor.config.AppConfig;
import com.gupymonitor.domain.dto.JobDTO;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Component
public class DiscordNotifier implements Notifier {

    private static final Logger log = LoggerFactory.getLogger(DiscordNotifier.class);
    private final AppConfig appConfig;
    private final WebClient webClient;
    private final ObjectMapper objectMapper;

    public DiscordNotifier(AppConfig appConfig, WebClient.Builder webClientBuilder, ObjectMapper objectMapper) {
        this.appConfig = appConfig;
        this.webClient = webClientBuilder.build();
        this.objectMapper = objectMapper;
    }

    @Override
    public void notifyNewJobs(List<JobDTO> newJobs, int updatedCount) {
        String webhookUrl = appConfig.getDiscordWebhookUrl();
        if (webhookUrl == null || webhookUrl.isBlank()) {
            return;
        }

        if (newJobs.isEmpty() && updatedCount == 0) {
            return;
        }

        log.info("Sending Discord notification ({} new jobs, {} updated)", newJobs.size(), updatedCount);

        List<Map<String, Object>> embeds = new ArrayList<>();
        for (JobDTO job : newJobs) {
            Map<String, Object> embed = new HashMap<>();
            embed.put("title", job.name());
            embed.put("url", job.url());
            embed.put("description", job.company() != null ? job.company() : "");
            embed.put("color", 5814783);
            embeds.add(embed);
        }

        List<List<Map<String, Object>>> batches = new ArrayList<>();
        for (int i = 0; i < embeds.size(); i += 10) {
            batches.add(embeds.subList(i, Math.min(i + 10, embeds.size())));
        }

        for (List<Map<String, Object>> batch : batches) {
            Map<String, Object> payload = new HashMap<>();
            payload.put("embeds", batch);
            
            try {
                webClient.post().uri(webhookUrl)
                        .bodyValue(payload)
                        .retrieve()
                        .toBodilessEntity()
                        .block();
            } catch (Exception e) {
                log.error("Failed to send Discord notification", e);
            }
        }
    }
}
