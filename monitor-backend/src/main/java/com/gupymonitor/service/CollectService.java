package com.gupymonitor.service;

import com.gupymonitor.collector.JobDetailCollector;
import com.gupymonitor.collector.NextDataExtractor;
import com.gupymonitor.collector.SearchCollector;
import com.gupymonitor.config.AppConfig;
import com.gupymonitor.domain.dto.JobDTO;
import com.gupymonitor.domain.model.Job;
import com.gupymonitor.domain.repository.JobRepository;
import com.gupymonitor.notifier.ConsoleNotifier;
import com.gupymonitor.notifier.DiscordNotifier;
import com.gupymonitor.notifier.Notifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Service
@Transactional
public class CollectService {

    private static final Logger log = LoggerFactory.getLogger(CollectService.class);
    private final SearchCollector searchCollector;
    private final JobDetailCollector jobDetailCollector;
    private final JobRepository jobRepository;
    private final AppConfig appConfig;
    private final List<Notifier> notifiers;

    public CollectService(SearchCollector searchCollector, JobDetailCollector jobDetailCollector,
                          JobRepository jobRepository, AppConfig appConfig, ConsoleNotifier consoleNotifier,
                          DiscordNotifier discordNotifier) {
        this.searchCollector = searchCollector;
        this.jobDetailCollector = jobDetailCollector;
        this.jobRepository = jobRepository;
        this.appConfig = appConfig;
        this.notifiers = List.of(consoleNotifier, discordNotifier);
    }

    public void runCollectCycle() {
        log.info("Starting collection cycle");
        
        List<String> jobUrls = searchCollector.collectJobUrls(appConfig);
        List<JobDTO> newJobs = new ArrayList<>();
        int updatedCount = 0;

        for (String url : jobUrls) {
            try {
                Optional<NextDataExtractor.JobRawData> rawDataOpt = jobDetailCollector.extractJobDetails(url);
                if (rawDataOpt.isPresent()) {
                    NextDataExtractor.JobRawData rawData = rawDataOpt.get();
                    boolean isNew = saveJob(rawData, url);
                    if (isNew) {
                        newJobs.add(JobDTO.fromEntity(toJob(rawData, url), true));
                    } else {
                        updatedCount++;
                    }
                }
            } catch (Exception e) {
                log.error("Failed to process job URL: {}", url, e);
            }
        }

        log.info("Collection complete: {} new jobs, {} updated jobs", newJobs.size(), updatedCount);

        if (appConfig.getNotifications().isConsole() || appConfig.getNotifications().isDiscord()) {
            for (Notifier notifier : notifiers) {
                if (notifier instanceof ConsoleNotifier && !appConfig.getNotifications().isConsole()) continue;
                if (notifier instanceof DiscordNotifier && !appConfig.getNotifications().isDiscord()) continue;
                notifier.notifyNewJobs(newJobs, updatedCount);
            }
        }
    }

    private boolean saveJob(NextDataExtractor.JobRawData rawData, String url) {
        Optional<Job> existingJobOpt = jobRepository.findById(rawData.getId());
        if (existingJobOpt.isPresent()) {
            Job existingJob = existingJobOpt.get();
            updateJob(existingJob, rawData, url);
            jobRepository.save(existingJob);
            return false;
        } else {
            Job newJob = toJob(rawData, url);
            jobRepository.save(newJob);
            return true;
        }
    }

    private Job toJob(NextDataExtractor.JobRawData rawData, String url) {
        Job job = new Job();
        job.setId(rawData.getId());
        job.setName(rawData.getName());
        job.setCompany(rawData.getCompany());
        job.setDescription(rawData.getDescription());
        job.setWorkplaceType(rawData.getWorkplaceType());
        job.setCity(rawData.getCity());
        job.setState(rawData.getState());
        job.setJobType(rawData.getJobType());
        job.setPublishedDate(rawData.getPublishedDate());
        job.setUpdatedAt(rawData.getUpdatedAt());
        job.setUrl(url);
        job.setRawJson(rawData.getRawJson());
        job.setVisualizada(false);
        job.setInscrito(false);
        job.setCreatedAt(OffsetDateTime.now());
        return job;
    }

    private void updateJob(Job job, NextDataExtractor.JobRawData rawData, String url) {
        job.setName(rawData.getName());
        job.setCompany(rawData.getCompany());
        job.setDescription(rawData.getDescription());
        job.setWorkplaceType(rawData.getWorkplaceType());
        job.setCity(rawData.getCity());
        job.setState(rawData.getState());
        job.setJobType(rawData.getJobType());
        job.setPublishedDate(rawData.getPublishedDate());
        job.setUpdatedAt(rawData.getUpdatedAt());
        job.setUrl(url);
        job.setRawJson(rawData.getRawJson());
    }
}
