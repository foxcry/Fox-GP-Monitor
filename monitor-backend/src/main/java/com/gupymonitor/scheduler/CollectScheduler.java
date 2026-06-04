package com.gupymonitor.scheduler;

import com.gupymonitor.config.AppConfig;
import com.gupymonitor.service.CollectService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.concurrent.atomic.AtomicBoolean;

@Component
@EnableScheduling
public class CollectScheduler {

    private static final Logger log = LoggerFactory.getLogger(CollectScheduler.class);
    private final CollectService collectService;
    private final AtomicBoolean running = new AtomicBoolean(false);

    public CollectScheduler(CollectService collectService) {
        this.collectService = collectService;
    }

    @Scheduled(fixedDelayString = "#{@appConfig.monitor.intervalMinutes * 60 * 1000}")
    public void scheduledCollection() {
        if (!running.compareAndSet(false, true)) {
            log.info("Collection already running, skipping");
            return;
        }

        try {
            collectService.runCollectCycle();
        } finally {
            running.set(false);
        }
    }
}
