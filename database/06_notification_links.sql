-- ============================================================
-- NextJob - link notifications to the message / user behind them
-- Loaded by deploy/reset_db.sh after 05.
-- On the running server run it ONCE:
--   sudo mysql nextjob < database/06_notification_links.sql
--
--   message_id  which chat message caused the notification
--   sender_id   who caused it (message sender, new follower, ...)
--
-- Opening a chat marks the 'message' notifications of THAT partner
-- as read (GET /api/messages/<partner_id>). Other notifications are
-- not touched and nothing is ever deleted.
-- ============================================================
USE nextjob;

ALTER TABLE notifications
    MODIFY type ENUM('offer','job','message','review','job_match','system','follow')
                NOT NULL DEFAULT 'system',
    ADD COLUMN message_id INT NULL AFTER type,
    ADD COLUMN sender_id  INT NULL AFTER message_id,
    ADD CONSTRAINT fk_notif_message FOREIGN KEY (message_id)
        REFERENCES messages (message_id) ON DELETE SET NULL,
    ADD CONSTRAINT fk_notif_sender FOREIGN KEY (sender_id)
        REFERENCES users (user_id) ON DELETE SET NULL,
    -- fast "mark read when chat opens" + "unread of this sender"
    ADD INDEX idx_notif_user_sender (user_id, type, sender_id, is_read);

-- ------------------------------------------------------------
-- Existing 'message' notifications: find their message.
-- send_message() inserted the message and the notification in the
-- same request, so they are at most a couple of seconds apart and
-- the text is "New message from <first name of the sender>".
-- Rows without a match simply stay NULL.
-- ------------------------------------------------------------
UPDATE notifications n
   SET n.message_id = (
        SELECT m.message_id
        FROM messages m
        JOIN users u ON u.user_id = m.sender_id
        WHERE m.receiver_id = n.user_id
          AND n.message = CONCAT('New message from ', u.first_name)
          AND ABS(TIMESTAMPDIFF(SECOND, m.sent_at, n.created_at)) <= 2
        ORDER BY ABS(TIMESTAMPDIFF(SECOND, m.sent_at, n.created_at)),
                 m.message_id DESC
        LIMIT 1)
 WHERE n.type = 'message' AND n.message_id IS NULL;

UPDATE notifications n
  JOIN messages m ON m.message_id = n.message_id
   SET n.sender_id = m.sender_id
 WHERE n.type = 'message' AND n.sender_id IS NULL;
