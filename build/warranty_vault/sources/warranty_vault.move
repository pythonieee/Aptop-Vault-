module warranty_vault::warranty_vault {
    use std::signer;
    use std::string::{Self, String};
    use std::vector;
    use aptos_framework::event::{Self, EventHandle};
    use aptos_framework::timestamp;
    use aptos_framework::account;

    /// Error codes
    const E_NOT_INITIALIZED: u64 = 1;
    const E_ALREADY_INITIALIZED: u64 = 2;
    const E_WARRANTY_NOT_FOUND: u64 = 3;
    const E_INVALID_WARRANTY_DATA: u64 = 4;
    const E_WARRANTY_EXPIRED: u64 = 5;
    const E_UNAUTHORIZED: u64 = 6;
    const E_INVALID_TIMESTAMP: u64 = 7;

    /// Warranty struct containing all warranty information
    struct Warranty has store, drop, copy {
        warranty_id: String,
        product_name: String,
        description: String,
        category: String,
        purchase_date: u64,
        expiry_date: u64,
        purchase_price: u64,
        retailer: String,
        retailer_address: String,
        serial_number: String,
        model_number: String,
        warranty_terms: String,
        created_at: u64,
        is_active: bool,
    }

    /// Resource stored under user's account containing their warranties
    struct WarrantyVault has key {
        warranties: vector<Warranty>,
        warranty_count: u64,
        warranty_created_events: EventHandle<WarrantyCreatedEvent>,
        warranty_verified_events: EventHandle<WarrantyVerifiedEvent>,
    }

    /// Event emitted when a warranty is created
    struct WarrantyCreatedEvent has drop, store {
        warranty_id: String,
        product_name: String,
        account_address: address,
        created_at: u64,
    }

    /// Event emitted when a warranty is verified
    struct WarrantyVerifiedEvent has drop, store {
        warranty_id: String,
        account_address: address,
        is_valid: bool,
        verified_at: u64,
    }

    /// Initialize warranty vault for an account
    public entry fun initialize_vault(account: &signer) {
        let account_addr = signer::address_of(account);
        
        // Check if vault already exists
        assert!(!exists<WarrantyVault>(account_addr), E_ALREADY_INITIALIZED);
        
        // Create new warranty vault
        let warranty_vault = WarrantyVault {
            warranties: vector::empty<Warranty>(),
            warranty_count: 0,
            warranty_created_events: account::new_event_handle<WarrantyCreatedEvent>(account),
            warranty_verified_events: account::new_event_handle<WarrantyVerifiedEvent>(account),
        };
        
        move_to(account, warranty_vault);
    }

    /// Create a new warranty
    public entry fun create_warranty(
        account: &signer,
        warranty_id: String,
        product_name: String,
        description: String,
        purchase_date: u64,
        expiry_date: u64,
        purchase_price: u64,
        retailer: String,
    ) acquires WarrantyVault {
        let account_addr = signer::address_of(account);
        
        // Validate input
        assert!(string::length(&warranty_id) > 0, E_INVALID_WARRANTY_DATA);
        assert!(string::length(&product_name) > 0, E_INVALID_WARRANTY_DATA);
        assert!(purchase_date <= timestamp::now_seconds(), E_INVALID_TIMESTAMP);
        assert!(expiry_date > purchase_date, E_INVALID_TIMESTAMP);
        
        // Initialize vault if it doesn't exist
        if (!exists<WarrantyVault>(account_addr)) {
            initialize_vault(account);
        };
        
        let warranty_vault = borrow_global_mut<WarrantyVault>(account_addr);
        
        // Check if warranty ID already exists
        let warranties_ref = &warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        while (i < len) {
            let warranty = vector::borrow(warranties_ref, i);
            assert!(warranty.warranty_id != warranty_id, E_INVALID_WARRANTY_DATA);
            i = i + 1;
        };
        
        // Create new warranty
        let new_warranty = Warranty {
            warranty_id: warranty_id,
            product_name: product_name,
            description: description,
            category: string::utf8(b"General"),
            purchase_date: purchase_date,
            expiry_date: expiry_date,
            purchase_price: purchase_price,
            retailer: retailer,
            retailer_address: string::utf8(b""),
            serial_number: string::utf8(b""),
            model_number: string::utf8(b""),
            warranty_terms: string::utf8(b""),
            created_at: timestamp::now_seconds(),
            is_active: true,
        };
        
        // Add warranty to vault
        vector::push_back(&mut warranty_vault.warranties, new_warranty);
        warranty_vault.warranty_count = warranty_vault.warranty_count + 1;
        
        // Emit event
        event::emit_event(&mut warranty_vault.warranty_created_events, WarrantyCreatedEvent {
            warranty_id: warranty_id,
            product_name: product_name,
            account_address: account_addr,
            created_at: timestamp::now_seconds(),
        });
    }

    /// Get warranty by ID
    #[view]
    public fun get_warranty(account_address: address, warranty_id: String): Warranty acquires WarrantyVault {
        assert!(exists<WarrantyVault>(account_address), E_NOT_INITIALIZED);
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        let warranties_ref = &warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        
        while (i < len) {
            let warranty = vector::borrow(warranties_ref, i);
            if (warranty.warranty_id == warranty_id) {
                return *warranty
            };
            i = i + 1;
        };
        
        abort E_WARRANTY_NOT_FOUND
    }

    /// Get all warranties for an account
    #[view]
    public fun get_all_warranties(account_address: address): vector<Warranty> acquires WarrantyVault {
        if (!exists<WarrantyVault>(account_address)) {
            return vector::empty<Warranty>()
        };
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        warranty_vault.warranties
    }

    /// Verify warranty validity
    #[view]
    public fun verify_warranty(account_address: address, warranty_id: String): bool acquires WarrantyVault {
        if (!exists<WarrantyVault>(account_address)) {
            return false
        };
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        let warranties_ref = &warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        let current_time = timestamp::now_seconds();
        
        while (i < len) {
            let warranty = vector::borrow(warranties_ref, i);
            if (warranty.warranty_id == warranty_id) {
                return warranty.is_active && warranty.expiry_date > current_time
            };
            i = i + 1;
        };
        
        false
    }

    /// Verify warranty and emit event
    public entry fun verify_warranty_with_event(
        account: &signer,
        warranty_owner: address,
        warranty_id: String
    ) acquires WarrantyVault {
        let is_valid = verify_warranty(warranty_owner, warranty_id);
        
        // If verifier has vault, emit event from their account
        let verifier_addr = signer::address_of(account);
        if (exists<WarrantyVault>(verifier_addr)) {
            let warranty_vault = borrow_global_mut<WarrantyVault>(verifier_addr);
            event::emit_event(&mut warranty_vault.warranty_verified_events, WarrantyVerifiedEvent {
                warranty_id: warranty_id,
                account_address: warranty_owner,
                is_valid: is_valid,
                verified_at: timestamp::now_seconds(),
            });
        };
    }

    /// Get warranty count for an account
    #[view]
    public fun get_warranty_count(account_address: address): u64 acquires WarrantyVault {
        if (!exists<WarrantyVault>(account_address)) {
            return 0
        };
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        warranty_vault.warranty_count
    }

    /// Check if warranty exists
    #[view]
    public fun warranty_exists(account_address: address, warranty_id: String): bool acquires WarrantyVault {
        if (!exists<WarrantyVault>(account_address)) {
            return false
        };
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        let warranties_ref = &warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        
        while (i < len) {
            let warranty = vector::borrow(warranties_ref, i);
            if (warranty.warranty_id == warranty_id) {
                return true
            };
            i = i + 1;
        };
        
        false
    }

    /// Get active warranties count
    #[view]
    public fun get_active_warranties_count(account_address: address): u64 acquires WarrantyVault {
        if (!exists<WarrantyVault>(account_address)) {
            return 0
        };
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        let warranties_ref = &warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        let active_count = 0;
        let current_time = timestamp::now_seconds();
        
        while (i < len) {
            let warranty = vector::borrow(warranties_ref, i);
            if (warranty.is_active && warranty.expiry_date > current_time) {
                active_count = active_count + 1;
            };
            i = i + 1;
        };
        
        active_count
    }

    /// Update warranty details (only by owner)
    public entry fun update_warranty(
        account: &signer,
        warranty_id: String,
        new_description: String,
        new_retailer: String,
        new_serial_number: String,
        new_model_number: String,
    ) acquires WarrantyVault {
        let account_addr = signer::address_of(account);
        assert!(exists<WarrantyVault>(account_addr), E_NOT_INITIALIZED);
        
        let warranty_vault = borrow_global_mut<WarrantyVault>(account_addr);
        let warranties_ref = &mut warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        
        while (i < len) {
            let warranty = vector::borrow_mut(warranties_ref, i);
            if (warranty.warranty_id == warranty_id) {
                warranty.description = new_description;
                warranty.retailer = new_retailer;
                warranty.serial_number = new_serial_number;
                warranty.model_number = new_model_number;
                return
            };
            i = i + 1;
        };
        
        abort E_WARRANTY_NOT_FOUND
    }

    /// Deactivate warranty (only by owner)
    public entry fun deactivate_warranty(account: &signer, warranty_id: String) acquires WarrantyVault {
        let account_addr = signer::address_of(account);
        assert!(exists<WarrantyVault>(account_addr), E_NOT_INITIALIZED);
        
        let warranty_vault = borrow_global_mut<WarrantyVault>(account_addr);
        let warranties_ref = &mut warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        
        while (i < len) {
            let warranty = vector::borrow_mut(warranties_ref, i);
            if (warranty.warranty_id == warranty_id) {
                warranty.is_active = false;
                return
            };
            i = i + 1;
        };
        
        abort E_WARRANTY_NOT_FOUND
    }

    // === View functions for testing and debugging ===

    #[view]
    public fun is_warranty_expired(account_address: address, warranty_id: String): bool acquires WarrantyVault {
        if (!exists<WarrantyVault>(account_address)) {
            return true
        };
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        let warranties_ref = &warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        let current_time = timestamp::now_seconds();
        
        while (i < len) {
            let warranty = vector::borrow(warranties_ref, i);
            if (warranty.warranty_id == warranty_id) {
                return warranty.expiry_date <= current_time
            };
            i = i + 1;
        };
        
        true // If not found, consider expired
    }

    #[view]
    public fun get_warranty_expiry_date(account_address: address, warranty_id: String): u64 acquires WarrantyVault {
        assert!(exists<WarrantyVault>(account_address), E_NOT_INITIALIZED);
        
        let warranty_vault = borrow_global<WarrantyVault>(account_address);
        let warranties_ref = &warranty_vault.warranties;
        let len = vector::length(warranties_ref);
        let i = 0;
        
        while (i < len) {
            let warranty = vector::borrow(warranties_ref, i);
            if (warranty.warranty_id == warranty_id) {
                return warranty.expiry_date
            };
            i = i + 1;
        };
        
        abort E_WARRANTY_NOT_FOUND
    }
}
