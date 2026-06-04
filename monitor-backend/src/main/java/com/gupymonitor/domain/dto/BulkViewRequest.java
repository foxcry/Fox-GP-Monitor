package com.gupymonitor.domain.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.util.List;

public record BulkViewRequest(
        @NotNull
        @Size(min = 1, max = 1000)
        List<Integer> ids
) {
}
