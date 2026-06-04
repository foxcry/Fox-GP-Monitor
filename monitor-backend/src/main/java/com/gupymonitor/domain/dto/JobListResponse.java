package com.gupymonitor.domain.dto;

import java.util.List;

public record JobListResponse(
        List<JobDTO> jobs,
        Long total,
        Integer offset
) {
}
