package com.rinl.inventory.model;

import jakarta.persistence.*;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;

import java.time.Instant;

/**
 * One row per SKU per warehouse. The @Table(indexes = ...) below is the
 * direct implementation of "optimized PostgreSQL using indexing" from
 * the resume bullet: warehouse_id and sku are looked up constantly by
 * the dashboard, so both get a B-tree index instead of a full table scan.
 */
@Entity
@Table(
    name = "inventory_items",
    indexes = {
        @Index(name = "idx_inventory_warehouse_id", columnList = "warehouse_id"),
        @Index(name = "idx_inventory_sku", columnList = "sku"),
        @Index(name = "idx_inventory_warehouse_sku", columnList = "warehouse_id,sku", unique = true)
    }
)
public class InventoryItem {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @NotBlank
    @Column(name = "warehouse_id", nullable = false)
    private String warehouseId;

    @NotBlank
    @Column(nullable = false)
    private String sku;

    @NotBlank
    @Column(nullable = false)
    private String description;

    @Min(0)
    @Column(nullable = false)
    private Integer quantity;

    @Min(0)
    @Column(name = "reorder_threshold", nullable = false)
    private Integer reorderThreshold = 20;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt = Instant.now();

    public InventoryItem() {}

    public InventoryItem(String warehouseId, String sku, String description, Integer quantity, Integer reorderThreshold) {
        this.warehouseId = warehouseId;
        this.sku = sku;
        this.description = description;
        this.quantity = quantity;
        this.reorderThreshold = reorderThreshold;
    }

    @PreUpdate
    public void onUpdate() {
        this.updatedAt = Instant.now();
    }

    public boolean isLowStock() {
        return quantity != null && reorderThreshold != null && quantity <= reorderThreshold;
    }

    // --- Getters and setters ---

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    public String getWarehouseId() { return warehouseId; }
    public void setWarehouseId(String warehouseId) { this.warehouseId = warehouseId; }

    public String getSku() { return sku; }
    public void setSku(String sku) { this.sku = sku; }

    public String getDescription() { return description; }
    public void setDescription(String description) { this.description = description; }

    public Integer getQuantity() { return quantity; }
    public void setQuantity(Integer quantity) { this.quantity = quantity; }

    public Integer getReorderThreshold() { return reorderThreshold; }
    public void setReorderThreshold(Integer reorderThreshold) { this.reorderThreshold = reorderThreshold; }

    public Instant getUpdatedAt() { return updatedAt; }
    public void setUpdatedAt(Instant updatedAt) { this.updatedAt = updatedAt; }
}
