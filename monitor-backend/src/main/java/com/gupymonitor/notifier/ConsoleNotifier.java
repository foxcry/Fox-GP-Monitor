package com.gupymonitor.notifier;

import com.gupymonitor.domain.dto.JobDTO;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
public class ConsoleNotifier implements Notifier {

    private static final Logger log = LoggerFactory.getLogger(ConsoleNotifier.class);

    @Override
    public void notifyNewJobs(List<JobDTO> newJobs, int updatedCount) {
        if (newJobs.isEmpty() && updatedCount == 0) {
            return;
        }

        log.info("=== Novas Vagas ===");
        log.info("Novas vagas: {}, Vagas atualizadas: {}", newJobs.size(), updatedCount);

        for (JobDTO job : newJobs) {
            System.out.printf("\nVaga: %s%nEmpresa: %s%nLink: %s%n",
                    job.name(), job.company(), job.url());
        }
    }
}
