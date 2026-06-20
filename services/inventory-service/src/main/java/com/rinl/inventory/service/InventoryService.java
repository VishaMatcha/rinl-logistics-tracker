package com.rinl.inventory.service;

import com.rinl.inventory.model.InventoryItem;
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;

import com.rinl.inventory.repository.InventoryItemRepository;

import java.util.List;
import java.util.Optional;

/**
 * Spring's @Cacheable annotation is the Java-side equivalent of the
 * Redis caching used in tracking-service's cache.py — same idea
 * (avoid re-hitting Postgres for hot reads), different mechanism.
 * Wired to Redis as the cache store via CacheConfig.
 */
@Service
public class InventoryService {

    private final InventoryItemRepository repository;

    public InventoryService(InventoryItemRepository repository) {
        this.repository = repository;
    }

    @Cacheable(value = "inventory-by-warehouse", key = "#warehouseId")
    public List<InventoryItem> getByWarehouse(String warehouseId) {
        return repository.findByWarehouseId(warehouseId);
    }

    public List<InventoryItem> getAll() {
        return repository.findAll();
    }

    public List<InventoryItem> getLowStock() {
        return repository.findLowStockItems();
    }

    public Optional<InventoryItem> getById(Long id) {
        return repository.findById(id);
    }

    @CacheEvict(value = "inventory-by-warehouse", key = "#item.warehouseId")
    public InventoryItem create(InventoryItem item) {
        return repository.save(item);
    }

    @CacheEvict(value = "inventory-by-warehouse", key = "#item.warehouseId")
    public InventoryItem update(InventoryItem item) {
        return repository.save(item);
    }

    public void delete(Long id) {
        repository.findById(id).ifPresent(item -> repository.deleteById(id));
    }
}
