package com.gupymonitor.domain.dto;

public record StatsDTO(
        long total,
        long novas,
        long visualizadas,
        long inscritas
) {
}
