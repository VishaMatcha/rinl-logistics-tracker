package com.rinl.inventory.controller;

import com.rinl.inventory.dto.InventoryItemRequest;
import com.rinl.inventory.model.InventoryItem;
import com.rinl.inventory.service.InventoryService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * REST endpoints for warehouse inventory:
 *   GET    /api/inventory                       -> everything
 *   GET    /api/inventory/warehouse/{id}         -> one warehouse (cached)
 *   GET    /api/inventory/low-stock              -> items at/under reorder threshold
 *   POST   /api/inventory                        -> create item
 *   PUT    /api/inventory/{id}                   -> update item
 *   DELETE /api/inventory/{id}                   -> remove item
 *
 * Auth is handled upstream by JwtAuthFilter — by the time a request
 * reaches these methods, it's already been verified. We don't need to
 * touch the token here at all, which keeps controllers clean.
 */
@RestController
@RequestMapping("/api/inventory")
public class InventoryController {

    private final InventoryService inventoryService;

    public InventoryController(InventoryService inventoryService) {
        this.inventoryService = inventoryService;
    }

    @GetMapping
    public List<InventoryItem> getAll() {
        return inventoryService.getAll();
    }

    @GetMapping("/warehouse/{warehouseId}")
    public List<InventoryItem> getByWarehouse(@PathVariable String warehouseId) {
        return inventoryService.getByWarehouse(warehouseId);
    }

    @GetMapping("/low-stock")
    public List<InventoryItem> getLowStock() {
        return inventoryService.getLowStock();
    }

    @GetMapping("/{id}")
    public ResponseEntity<InventoryItem> getById(@PathVariable Long id) {
        return inventoryService.getById(id)
                .map(ResponseEntity::ok)
                .orElseGet(() -> ResponseEntity.notFound().build());
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public InventoryItem create(@Valid @RequestBody InventoryItemRequest request) {
        InventoryItem item = new InventoryItem(
                request.getWarehouseId(),
                request.getSku(),
                request.getDescription(),
                request.getQuantity(),
                request.getReorderThreshold() != null ? request.getReorderThreshold() : 20
        );
        return inventoryService.create(item);
    }

    @PutMapping("/{id}")
    public ResponseEntity<InventoryItem> update(@PathVariable Long id, @Valid @RequestBody InventoryItemRequest request) {
        return inventoryService.getById(id)
                .map(existing -> {
                    existing.setWarehouseId(request.getWarehouseId());
                    existing.setSku(request.getSku());
                    existing.setDescription(request.getDescription());
                    existing.setQuantity(request.getQuantity());
                    if (request.getReorderThreshold() != null) {
                        existing.setReorderThreshold(request.getReorderThreshold());
                    }
                    return ResponseEntity.ok(inventoryService.update(existing));
                })
                .orElseGet(() -> ResponseEntity.notFound().build());
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        inventoryService.delete(id);
    }
}
