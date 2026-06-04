package com.gupymonitor.api.rest;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.gupymonitor.service.ExportService;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/jobs/export")
public class ExportController {

    private final ExportService exportService;

    public ExportController(ExportService exportService) {
        this.exportService = exportService;
    }

    @GetMapping
    public ResponseEntity<String> exportJobs(@RequestParam(defaultValue = "json") String format) throws JsonProcessingException {
        String content;
        String contentType;
        String fileName;

        if ("csv".equalsIgnoreCase(format)) {
            content = exportService.exportToCsv();
            contentType = MediaType.TEXT_PLAIN_VALUE;
            fileName = "jobs.csv";
        } else {
            content = exportService.exportToJson();
            contentType = MediaType.APPLICATION_JSON_VALUE;
            fileName = "jobs.json";
        }

        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"" + fileName + "\"")
                .contentType(MediaType.parseMediaType(contentType))
                .body(content);
    }
}
