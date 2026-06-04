package com.gupymonitor.collector;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.Optional;

@Component
public class JobDetailCollector {

    private static final Logger log = LoggerFactory.getLogger(JobDetailCollector.class);
    private final WebClient webClient;
    private final NextDataExtractor nextDataExtractor;
    private final BrowserManager browserManager;

    public JobDetailCollector(WebClient.Builder webClientBuilder, NextDataExtractor nextDataExtractor, BrowserManager browserManager) {
        this.webClient = webClientBuilder.baseUrl("https://portal.gupy.io").build();
        this.nextDataExtractor = nextDataExtractor;
        this.browserManager = browserManager;
    }

    public Optional<NextDataExtractor.JobRawData> extractJobDetails(String url) {
        Optional<NextDataExtractor.JobRawData> result = extractViaWebClient(url);
        if (result.isEmpty()) {
            log.warn("WebClient extraction failed for {}, falling back to Playwright", url);
            return extractViaPlaywright(url);
        }
        return result;
    }

    private Optional<NextDataExtractor.JobRawData> extractViaWebClient(String url) {
        try {
            String html = webClient.get().uri(url.startsWith("http") ? url : "https://portal.gupy.io" + url)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();
            if (html != null) {
                return nextDataExtractor.extract(html);
            }
            return Optional.empty();
        } catch (Exception e) {
            log.error("Error extracting via WebClient: {}", url, e);
            return Optional.empty();
        }
    }

    private Optional<NextDataExtractor.JobRawData> extractViaPlaywright(String url) {
        try (var context = browserManager.createContext()) {
            var page = context.newPage();
            page.navigate(url.startsWith("http") ? url : "https://portal.gupy.io" + url);
            String html = page.content();
            page.close();
            return nextDataExtractor.extract(html);
        } catch (Exception e) {
            log.error("Error extracting via Playwright: {}", url, e);
            return Optional.empty();
        }
    }
}
