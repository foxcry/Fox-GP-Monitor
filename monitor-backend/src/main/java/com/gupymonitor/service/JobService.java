package com.gupymonitor.service;

import com.gupymonitor.api.exception.JobNotFoundException;
import com.gupymonitor.domain.dto.JobDTO;
import com.gupymonitor.domain.dto.JobFilters;
import com.gupymonitor.domain.dto.JobListResponse;
import com.gupymonitor.domain.model.Job;
import com.gupymonitor.domain.repository.JobRepository;
import com.gupymonitor.domain.repository.JobSpecifications;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.OffsetDateTime;
import java.util.List;

@Service
@Transactional
public class JobService {

    private final JobRepository jobRepository;

    public JobService(JobRepository jobRepository) {
        this.jobRepository = jobRepository;
    }

    public JobListResponse listJobs(JobFilters filters, boolean brief) {
        Specification<Job> spec = JobSpecifications.byStatus(
                filters.novas(),
                filters.visualizadas(),
                filters.inscritas()
        );

        if (filters.search() != null && !filters.search().isBlank()) {
            spec = spec.and(JobSpecifications.searchByTerm(filters.search()));
        }

        PageRequest pageRequest = PageRequest.of(
                filters.offset() / filters.limit(),
                filters.limit(),
                Sort.by(Sort.Direction.DESC, "publishedDate").nullsLast()
        );

        Page<Job> page = jobRepository.findAll(spec, pageRequest);

        List<JobDTO> jobs = page.getContent().stream()
                .map(job -> JobDTO.fromEntity(job, !brief))
                .toList();

        return new JobListResponse(jobs, page.getTotalElements(), filters.offset());
    }

    public JobDTO getJob(Integer jobId) {
        Job job = jobRepository.findById(jobId)
                .orElseThrow(() -> new JobNotFoundException(jobId));
        return JobDTO.fromEntity(job, true);
    }

    public void markViewed(Integer jobId) {
        Job job = jobRepository.findById(jobId)
                .orElseThrow(() -> new JobNotFoundException(jobId));
        job.setVisualizada(true);
        jobRepository.save(job);
    }

    public void markApplied(Integer jobId) {
        Job job = jobRepository.findById(jobId)
                .orElseThrow(() -> new JobNotFoundException(jobId));
        job.setInscrito(true);
        job.setAplicadoEm(OffsetDateTime.now());
        jobRepository.save(job);
    }

    public int bulkMarkViewed(List<Integer> ids) {
        return jobRepository.bulkMarkViewed(ids);
    }
}
