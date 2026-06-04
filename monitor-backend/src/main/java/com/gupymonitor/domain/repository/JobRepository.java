package com.gupymonitor.domain.repository;

import com.gupymonitor.domain.model.Job;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;

public interface JobRepository extends JpaRepository<Job, Integer>, JpaSpecificationExecutor<Job> {

    @Query("SELECT COUNT(j) FROM Job j WHERE j.visualizada = false")
    long countNovas();

    @Query("SELECT COUNT(j) FROM Job j WHERE j.visualizada = true")
    long countVisualizadas();

    @Query("SELECT COUNT(j) FROM Job j WHERE j.inscrito = true")
    long countInscritas();

    @Modifying
    @Query("UPDATE Job j SET j.visualizada = true WHERE j.id IN :ids")
    int bulkMarkViewed(@Param("ids") List<Integer> ids);
}
