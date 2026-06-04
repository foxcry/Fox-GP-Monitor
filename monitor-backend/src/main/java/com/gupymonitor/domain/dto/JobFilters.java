package com.gupymonitor.domain.dto;

public record JobFilters(
        boolean novas,
        boolean visualizadas,
        boolean inscritas,
        String search,
        int limit,
        int offset
) {
}
