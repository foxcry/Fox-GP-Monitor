package com.gupymonitor.domain.dto;

import com.gupymonitor.domain.model.Job;

import java.time.OffsetDateTime;
import java.util.Map;

public record JobDTO(
        Integer id,
        String name,
        String company,
        String description,
        String workplaceType,
        String city,
        String state,
        String jobType,
        OffsetDateTime publishedDate,
        OffsetDateTime updatedAt,
        String url,
        Boolean visualizada,
        Boolean inscrito,
        String statusCandidatura,
        OffsetDateTime aplicadoEm,
        OffsetDateTime createdAt,
        Map<String, Object> rawJson
) {
    public static JobDTO fromEntity(Job job, boolean includeRawJson) {
        return new JobDTO(
                job.getId(),
                job.getName(),
                job.getCompany(),
                job.getDescription(),
                job.getWorkplaceType(),
                job.getCity(),
                job.getState(),
                job.getJobType(),
                job.getPublishedDate(),
                job.getUpdatedAt(),
                job.getUrl(),
                job.getVisualizada(),
                job.getInscrito(),
                job.getStatusCandidatura(),
                job.getAplicadoEm(),
                job.getCreatedAt(),
                includeRawJson ? job.getRawJson() : null
        );
    }
}
