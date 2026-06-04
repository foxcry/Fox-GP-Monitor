package com.gupymonitor.notifier;

import com.gupymonitor.domain.dto.JobDTO;

import java.util.List;

public interface Notifier {
    void notifyNewJobs(List<JobDTO> newJobs, int updatedCount);
}
