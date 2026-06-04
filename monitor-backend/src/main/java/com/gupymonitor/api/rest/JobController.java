package com.gupymonitor.api.rest;

import com.gupymonitor.domain.dto.BulkViewRequest;
import com.gupymonitor.domain.dto.JobDTO;
import com.gupymonitor.domain.dto.JobFilters;
import com.gupymonitor.domain.dto.JobListResponse;
import com.gupymonitor.service.JobService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/jobs")
public class JobController {

    private final JobService jobService;

    public JobController(JobService jobService) {
        this.jobService = jobService;
    }

    @GetMapping
    public ResponseEntity<JobListResponse> listJobs(
            @RequestParam(defaultValue = "false") boolean novas,
            @RequestParam(defaultValue = "false") boolean visualizadas,
            @RequestParam(defaultValue = "false") boolean inscritas,
            @RequestParam(defaultValue = "50") int limit,
            @RequestParam(defaultValue = "0") int offset,
            @RequestParam(required = false) String search,
            @RequestParam(defaultValue = "false") boolean brief
    ) {
        JobFilters filters = new JobFilters(novas, visualizadas, inscritas, search, limit, offset);
        return ResponseEntity.ok(jobService.listJobs(filters, brief));
    }

    @GetMapping("/{jobId}")
    public ResponseEntity<JobDTO> getJob(@PathVariable Integer jobId) {
        return ResponseEntity.ok(jobService.getJob(jobId));
    }

    @PostMapping("/{jobId}/view")
    public ResponseEntity<Map<String, Object>> markViewed(@PathVariable Integer jobId) {
        jobService.markViewed(jobId);
        return ResponseEntity.ok(Map.of("success", true));
    }

    @PostMapping("/{jobId}/apply")
    public ResponseEntity<Map<String, Object>> markApplied(@PathVariable Integer jobId) {
        jobService.markApplied(jobId);
        return ResponseEntity.ok(Map.of("success", true));
    }

    @PostMapping("/bulk/view")
    public ResponseEntity<Map<String, Object>> bulkMarkViewed(@Valid @RequestBody BulkViewRequest request) {
        int updated = jobService.bulkMarkViewed(request.ids());
        return ResponseEntity.ok(Map.of("success", true, "updated", updated));
    }
}
