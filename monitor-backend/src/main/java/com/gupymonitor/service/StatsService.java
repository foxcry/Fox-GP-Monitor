package com.gupymonitor.service;

import com.gupymonitor.domain.dto.StatsDTO;
import com.gupymonitor.domain.repository.JobRepository;
import org.springframework.stereotype.Service;

@Service
public class StatsService {

    private final JobRepository jobRepository;

    public StatsService(JobRepository jobRepository) {
        this.jobRepository = jobRepository;
    }

    public StatsDTO getStats() {
        return new StatsDTO(
                jobRepository.count(),
                jobRepository.countNovas(),
                jobRepository.countVisualizadas(),
                jobRepository.countInscritas()
        );
    }
}
