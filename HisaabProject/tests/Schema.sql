create database Hisaab;

use Hisaab;

-- Members

create table Members (
Member_Id int auto_increment primary key,
Member_Name varchar(100) not null,
Phone varchar(10) not null unique,
Created_At timestamp default current_timestamp
);

-- Expense Groups

create table Expense_Groups (
Group_Id int auto_increment primary key,
Group_Name varchar(100) not null,
Created_At timestamp default current_timestamp
);

-- Group Members

create table Group_Members (
Group_Id int,
Member_Id int,
Joined_At timestamp default current_timestamp,
primary key (Group_Id, Member_Id),
foreign key (Group_Id) references Expense_Groups(Group_Id) on delete cascade,
foreign key (Member_Id) references Members(Member_Id) on delete cascade
);

-- Expenses

create table Expenses (
Expense_Id int auto_increment primary key,
Group_Id int not null,
Paid_By int not null,
Title varchar(200) not null,
Category enum('Food', 'Travel', 'Stay', 'Shopping', 'Other') not null,
Amount decimal(10,2) not null check (Amount > 0),
Split_Type enum('equal', 'exact', 'percent') not null,
Expense_Date date not null,
Created_At timestamp default current_timestamp,
foreign key (Group_Id) references Expense_Groups(Group_Id) on delete cascade,
foreign key (Paid_By) references Members(Member_Id)
);

-- Expense Splits

create table Expense_Splits (
Split_Id int auto_increment primary key,
Expense_Id int not null,
Member_Id int not null,
Share_Amount decimal(10,2) not null check (Share_Amount >= 0),
unique (Expense_Id, Member_Id),
foreign key (Expense_Id) references Expenses(Expense_Id) on delete cascade,
foreign key (Member_Id) references Members(Member_Id)
);

-- Settlements

create table Settlements (
Settlement_Id int auto_increment primary key,
Group_Id int not null,
Paid_By int not null,
Paid_To int not null,
Amount decimal(10,2) not null check (Amount > 0),
Settled_On date not null,
check (Paid_By <> Paid_To),
foreign key (Group_Id)
references Expense_Groups(Group_Id) on delete cascade,
foreign key (Paid_By) references Members(Member_Id),
foreign key (Paid_To) references Members(Member_Id)
);

show tables;

describe members;

describe expense_groups;

describe group_members;

describe expenses;

describe expense_splits;

describe settlements;