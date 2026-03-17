package org.otp.dcas_banking_system.repository;
import org.otp.dcas_banking_system.model.Transaction;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface TransactionRepository extends JpaRepository<Transaction, Long> {
    // Find transactions including user, order by date
    List<Transaction> findBySenderUsernameOrReceiverUsernameOrderByTimestampDesc(String sender, String receiver);
}