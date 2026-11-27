class AddTwoNumbers {
public:
    /**
     * @param l1 first number (reversed digits)
     * @param l2 second number (reversed digits)
     * @return   the sum (reversed digits)
     */
    ListNode* addTwoNumbers(ListNode* l1, ListNode* l2) {
        ListNode* head = new ListNode(0);     // dummy head
        ListNode* ptr = head;
        int carry = 0;

        while (l1 || l2) {
            int sum = (l1 ? l1->val : 0) + (l2 ? l2->val : 0) + carry;
            ptr->next = new ListNode(sum % 10);
            ptr = ptr->next;
            carry = sum / 10;

            if (l1) l1 = l1->next;
            if (l2) l2 = l2->next;
        }

        if (carry) ptr->next = new ListNode(carry);   // final carry node
        return head->next;
    }
};
