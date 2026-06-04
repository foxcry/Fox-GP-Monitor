package com.gupymonitor.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.gupymonitor.domain.model.Job;
import com.gupymonitor.domain.repository.JobRepository;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;

import java.io.StringWriter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class ExportService {

    private final JobRepository jobRepository;
    private final ObjectMapper objectMapper;

    public ExportService(JobRepository jobRepository) {
        this.jobRepository = jobRepository;
        this.objectMapper = new ObjectMapper().registerModule(new JavaTimeModule());
    }

    public String exportToJson() throws JsonProcessingException {
        List<Job> jobs = jobRepository.findAll(Sort.by(Sort.Direction.DESC, "publishedDate").nullsLast());
        return objectMapper.writeValueAsString(jobs.stream().map(this::toMap).toList());
    }

    public String exportToCsv() {
        List<Job> jobs = jobRepository.findAll(Sort.by(Sort.Direction.DESC, "publishedDate").nullsLast());
        if (jobs.isEmpty()) {
            return "";
        }

        StringWriter writer = new StringWriter();
        List<String> headers = List.of("id", "name", "company", "description", "workplaceType", "city", "state", "jobType", "publishedDate", "updatedAt", "url", "visualizada", "inscrito", "statusCandidatura", "aplicadoEm", "createdAt");
        
        // Write headers
        writer.append(String.join(",", headers)).append("\n");
        
        for (Job job : jobs) {
            writer.append(job.getId().toString()).append(",");
            writer.append(escapeCsv(job.getName())).append(",");
            writer.append(escapeCsv(job.getCompany())).append(",");
            writer.append(escapeCsv(job.getDescription())).append(",");
            writer.append(escapeCsv(job.getWorkplaceType())).append(",");
            writer.append(escapeCsv(job.getCity())).append(",");
            writer.append(escapeCsv(job.getState())).append(",");
            writer.append(escapeCsv(job.getJobType())).append(",");
            writer.append(job.getPublishedDate() != null ? job.getPublishedDate().toString() : "").append(",");
            writer.append(job.getUpdatedAt() != null ? job.getUpdatedAt().toString() : "").append(",");
            writer.append(escapeCsv(job.getUrl())).append(",");
            writer.append(job.getVisualizada() != null ? job.getVisualizada().toString() : "false").append(",");
            writer.append(job.getInscrito() != null ? job.getInscrito().toString() : "false").append(",");
            writer.append(escapeCsv(job.getStatusCandidatura())).append(",");
            writer.append(job.getAplicadoEm() != null ? job.getAplicadoEm().toString() : "").append(",");
            writer.append(job.getCreatedAt() != null ? job.getCreatedAt().toString() : "").append("\n");
        }
        
        return writer.toString();
    }

    private Map<String, Object> toMap(Job job) {
        Map<String, Object> map = new HashMap<>();
        map.put("id", job.getId());
        map.put("name", job.getName());
        map.put("company", job.getCompany());
        map.put("description", job.getDescription());
        map.put("workplaceType", job.getWorkplaceType());
        map.put("city", job.getCity());
        map.put("state", job.getState());
        map.put("jobType", job.getJobType());
        map.put("publishedDate", job.getPublishedDate());
        map.put("updatedAt", job.getUpdatedAt());
        map.put("url", job.getUrl());
        map.put("visualizada", job.getVisualizada());
        map.put("inscrito", job.getInscrito());
        map.put("statusCandidatura", job.getStatusCandidatura());
        map.put("aplicadoEm", job.getAplicadoEm());
        map.put("createdAt", job.getCreatedAt());
        map.put("rawJson", job.getRawJson());
        return map;
    }

    private String escapeCsv(String value) {
        if (value == null) {
            return "";
        }
        if (value.contains(",") || value.contains("\"") || value.contains("\n")) {
            return "\"" + value.replace("\"", "\"\"") + "\"";
        }
        return value;
    }
}
