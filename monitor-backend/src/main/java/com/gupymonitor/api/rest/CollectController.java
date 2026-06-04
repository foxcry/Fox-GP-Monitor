package com.gupymonitor.api.rest;

import com.gupymonitor.service.CollectService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/collect")
public class CollectController {

    private final CollectService collectService;

    public CollectController(CollectService collectService) {
        this.collectService = collectService;
    }

    @PostMapping
    public ResponseEntity<Map<String, Object>> triggerCollect() {
        // TODO: Call actual collect logic
        return ResponseEntity.ok(Map.of("success", true));
    }
}
