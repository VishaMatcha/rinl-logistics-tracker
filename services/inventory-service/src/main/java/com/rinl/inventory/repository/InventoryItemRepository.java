package com.rinl.inventory.repository;

import com.rinl.inventory.model.InventoryItem;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface InventoryItemRepository extends JpaRepository<InventoryItem, Long> {

    List<InventoryItem> findByWarehouseId(String warehouseId);

    Optional<InventoryItem> findByWarehouseIdAndSku(String warehouseId, String sku);

    // Uses the composite index declared on the entity — fast even with
    // a very large inventory table.
    @Query("SELECT i FROM InventoryItem i WHERE i.quantity <= i.reorderThreshold")
    List<InventoryItem> findLowStockItems();

    @Query("SELECT i FROM InventoryItem i WHERE i.warehouseId = :warehouseId AND i.quantity <= i.reorderThreshold")
    List<InventoryItem> findLowStockItemsByWarehouse(@Param("warehouseId") String warehouseId);
}
