package com.gupymonitor.domain.repository;

import com.gupymonitor.domain.model.ApplicationLog;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ApplicationLogRepository extends JpaRepository<ApplicationLog, Long> {
}
