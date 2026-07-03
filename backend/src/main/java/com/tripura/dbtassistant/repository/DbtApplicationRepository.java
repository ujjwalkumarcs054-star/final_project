package com.tripura.dbtassistant.repository;

import com.tripura.dbtassistant.model.entity.DbtApplication;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.Optional;

@Repository
public interface DbtApplicationRepository extends JpaRepository<DbtApplication, Long> {
    Optional<DbtApplication> findByApplicationId(String applicationId);
}